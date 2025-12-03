#!/usr/bin/env python3
"""
ASM L'Aquila to Home Assistant Waste Collection API Bridge (V2)

This server fetches waste collection data from the new ASM L'Aquila API
and converts it to a format compatible with Home Assistant waste_collection_schedule integration.

Usage:
    python asm_bridge.py

Endpoints:
    /waste-schedule/<date> - Get collection for specific date (YYYY-MM-DD)
    /waste-schedule/today   - Get today's collection
    /waste-schedule/tomorrow - Get tomorrow's collection
    /health                 - Health check
    /debug/calendar         - Raw calendar data for debugging
    /municipalities         - List available municipalities

Dependencies:
    pip install fastapi uvicorn requests
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uvicorn
from zoneinfo import ZoneInfo


app = FastAPI(
    title="ASM L'Aquila Waste Collection Bridge",
    description="Bridge API to convert ASM L'Aquila waste data to Home Assistant format",
    version="2.0.0"
)

# Mount static files directory for assets (images, etc.)
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Configuration
BASE_URL = "https://new.asmaq.it/app"
TIMEZONE = ZoneInfo("Europe/Rome")

# Cache for calendar data per municipality
calendar_cache = {}

# Day name mapping (Italian to weekday index)
DAY_MAP = {
    "lun": 0,  # Monday
    "mar": 1,  # Tuesday
    "mer": 2,  # Wednesday
    "gio": 3,  # Thursday
    "ven": 4,  # Friday
    "sab": 5,  # Saturday
    "dom": 6   # Sunday
}

# Waste type name mapping (API names to official full names)
WASTE_TYPE_NAMES = {
    "Organico": "Organico e Bioplastiche",
    "Vetro": "Vetro",
    "Indifferenziato": "Secco Residuo Indifferenziato",
    "Plastica": "Plastica, Metalli e Alluminio",
    "Carta": "Carta Cartone e Tetra Pak",
    "Nessuna raccolta": "Nessuna raccolta"
}

# Waste type to icon mapping
WASTE_ICONS = {
    "Organico e Bioplastiche": "mdi:leaf",
    "Vetro": "mdi:bottle-wine",
    "Secco Residuo Indifferenziato": "mdi:trash-can",
    "Plastica, Metalli e Alluminio": "mdi:bottle-soda",
    "Carta Cartone e Tetra Pak": "mdi:newspaper",
    "Nessuna raccolta": "mdi:cancel"
}

def get_cache_key(municipality_id: int) -> str:
    """Generate cache key for municipality"""
    return f"municipality_{municipality_id}"

async def fetch_municipalities() -> List[Dict]:
    """Fetch list of municipalities from ASM API"""
    try:
        response = requests.post(
            f"{BASE_URL}/Home/getIndexInfo",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        if data.get("err") != 0:
            raise HTTPException(status_code=500, detail=data.get("msg", "API error"))

        return data.get("dts", {}).get("comuni", [])
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Unable to fetch municipalities: {e}")

async def fetch_calendar(municipality_id: int = 1) -> Dict:
    """Fetch and cache waste collection calendar for a municipality"""
    cache_key = get_cache_key(municipality_id)
    now = datetime.now(TIMEZONE)

    # Check cache
    if cache_key in calendar_cache:
        cached_data = calendar_cache[cache_key]
        age = (now - cached_data["last_update"]).total_seconds()
        if age < cached_data["ttl"]:
            print(f"Using cached calendar for municipality {municipality_id} (age: {age:.0f}s)")
            return cached_data["data"]

    # Fetch from API
    try:
        print(f"Fetching calendar for municipality {municipality_id}")
        response = requests.post(
            f"{BASE_URL}/Home/getCalendar",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={"comunePreferito": str(municipality_id)},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        if data.get("err") != 0:
            raise HTTPException(status_code=500, detail=data.get("msg", "API error"))

        calendar_data = data.get("dts", {})

        # Cache the result
        calendar_cache[cache_key] = {
            "data": calendar_data,
            "last_update": now,
            "ttl": 86400  # 24 hours - calendar doesn't change often
        }

        return calendar_data
    except requests.RequestException as e:
        # Try to use cached data if available
        if cache_key in calendar_cache:
            print(f"API failed, using stale cached data: {e}")
            return calendar_cache[cache_key]["data"]
        raise HTTPException(status_code=503, detail=f"Unable to fetch calendar: {e}")

def parse_exception_date(exception_str: str, year: int) -> Optional[datetime]:
    """Parse exception date string (format: 'day-month' where month is 0-indexed)"""
    try:
        parts = exception_str.split('-')
        if len(parts) != 2:
            return None
        day = int(parts[0])
        month = int(parts[1]) + 1  # Month is 0-indexed in API, need to add 1
        return datetime(year, month, day, tzinfo=TIMEZONE)
    except (ValueError, IndexError):
        print(f"Warning: Could not parse exception date '{exception_str}'")
        return None

def get_collection_for_date(calendar: Dict, target_date: datetime) -> List[Dict]:
    """Get waste collection for a specific date from calendar data"""
    collections = []

    # Check exceptions first
    exceptions = calendar.get("eccezioni", [])
    for exception in exceptions:
        exception_date = parse_exception_date(exception.get("data", ""), target_date.year)
        if exception_date and exception_date.date() == target_date.date():
            # Exception found - use exception data
            nome = exception.get("nome", "")
            if nome and nome != "Nessuna raccolta":
                # Map to official full name
                full_name = WASTE_TYPE_NAMES.get(nome, nome)
                collections.append({
                    "date": target_date.strftime("%Y-%m-%d"),
                    "waste_type": full_name,
                    "icon": WASTE_ICONS.get(full_name, "mdi:delete"),
                    "color": exception.get("colore", "#666666"),
                    "is_exception": True
                })
            return collections  # Return early - exceptions override regular schedule

    # No exception - use regular weekly schedule
    weekday = target_date.weekday()
    day_key = None
    for italian_day, day_index in DAY_MAP.items():
        if day_index == weekday:
            day_key = italian_day
            break

    if day_key and day_key in calendar:
        waste_types = calendar[day_key]
        if isinstance(waste_types, list):
            for waste in waste_types:
                nome = waste.get("nome", "")
                if nome and nome != "Nessuna raccolta":
                    # Map to official full name
                    full_name = WASTE_TYPE_NAMES.get(nome, nome)
                    collections.append({
                        "date": target_date.strftime("%Y-%m-%d"),
                        "waste_type": full_name,
                        "icon": WASTE_ICONS.get(full_name, "mdi:delete"),
                        "color": waste.get("colore", "#666666"),
                        "is_exception": False
                    })

    return collections

@app.get("/info")
async def root():
    """Service information"""
    return {
        "service": "ASM L'Aquila Waste Collection Bridge",
        "version": "2.0.0",
        "api_version": "new.asmaq.it/app (v2.1)",
        "endpoints": {
            "/waste-schedule/{date}": "Get collection for specific date (YYYY-MM-DD), optional ?municipality=<id>",
            "/waste-schedule/today": "Get today's collection, optional ?municipality=<id>",
            "/waste-schedule/tomorrow": "Get tomorrow's collection, optional ?municipality=<id>",
            "/municipalities": "List available municipalities",
            "/health": "Health check",
            "/debug/calendar": "Raw calendar data, optional ?municipality=<id>"
        }
    }

@app.get("/municipalities")
async def get_municipalities():
    """Get list of available municipalities"""
    municipalities = await fetch_municipalities()
    return {
        "municipalities": municipalities,
        "count": len(municipalities),
        "default": 1  # L'Aquila
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        calendar = await fetch_calendar(municipality_id=1)
        cache_key = get_cache_key(1)
        cached = calendar_cache.get(cache_key, {})

        return {
            "status": "healthy",
            "api_url": BASE_URL,
            "last_update": cached.get("last_update").isoformat() if cached.get("last_update") else None,
            "cache_ttl": cached.get("ttl", 86400),
            "has_calendar_data": bool(calendar)
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {e}")

@app.get("/waste-schedule/today")
async def get_today_schedule(municipality: int = Query(1, ge=1, le=7)):
    """Get waste collection schedule for today"""
    today = datetime.now(TIMEZONE).replace(hour=0, minute=0, second=0, microsecond=0)
    calendar = await fetch_calendar(municipality_id=municipality)
    collections = get_collection_for_date(calendar, today)
    return {
        "date": today.strftime("%Y-%m-%d"),
        "municipality_id": municipality,
        "collections": collections,
        "count": len(collections)
    }

@app.get("/waste-schedule/tomorrow")
async def get_tomorrow_schedule(municipality: int = Query(1, ge=1, le=7)):
    """Get waste collection schedule for tomorrow"""
    tomorrow = (datetime.now(TIMEZONE) + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    calendar = await fetch_calendar(municipality_id=municipality)
    collections = get_collection_for_date(calendar, tomorrow)
    return {
        "date": tomorrow.strftime("%Y-%m-%d"),
        "municipality_id": municipality,
        "collections": collections,
        "count": len(collections)
    }

@app.get("/waste-schedule/{date}")
async def get_schedule_for_date(date: str, municipality: int = Query(1, ge=1, le=7)):
    """Get waste collection schedule for a specific date (YYYY-MM-DD)"""
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=TIMEZONE)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    calendar = await fetch_calendar(municipality_id=municipality)
    collections = get_collection_for_date(calendar, target_date)
    return {
        "date": date,
        "municipality_id": municipality,
        "collections": collections,
        "count": len(collections)
    }

@app.get("/debug/calendar")
async def debug_calendar(municipality: int = Query(1, ge=1, le=7)):
    """Get raw calendar data for debugging"""
    calendar = await fetch_calendar(municipality_id=municipality)
    cache_key = get_cache_key(municipality)
    cached = calendar_cache.get(cache_key, {})

    return {
        "municipality_id": municipality,
        "calendar": calendar,
        "cache_info": {
            "last_update": cached.get("last_update").isoformat() if cached.get("last_update") else None,
            "ttl": cached.get("ttl", 86400)
        }
    }

@app.get("/", response_class=HTMLResponse)
async def web_interface():
    """Serve the web interface"""
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="index.html not found")

if __name__ == "__main__":
    print("Starting ASM L'Aquila Bridge...")
    uvicorn.run("asm_bridge:app", host="0.0.0.0", port=8000, reload=True)
