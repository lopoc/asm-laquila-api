#!/usr/bin/env python3
"""
ASM L'Aquila to Home Assistant Waste Collection API Bridge (Updated)

This server fetches waste collection data from ASM L'Aquila and converts it 
to a format compatible with Home Assistant waste_collection_schedule integration.

Usage:
    python asm_bridge.py

Endpoints:
    /waste-schedule/<date> - Get collection for specific date (YYYY-MM-DD)
    /waste-schedule/today   - Get today's collection
    /waste-schedule/tomorrow - Get tomorrow's collection
    /health                 - Health check
    /debug/events           - Raw events for debugging

Dependencies:
    pip install fastapi uvicorn requests python-dateutil
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import datetime, timedelta
from typing import List, Dict
import uvicorn
from zoneinfo import ZoneInfo


app = FastAPI(
    title="ASM L'Aquila Waste Collection Bridge",
    description="Bridge API to convert ASM L'Aquila waste data to Home Assistant format",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache for ASM data
cache = {
    "data": None,
    "last_update": None,
    "ttl": 3600  # 1 hour
}

# Waste type mapping
WASTE_TYPES = {
    "carta": {"icon": "mdi:newspaper", "names": ["carta", "cartone", "tetra pak"]},
    "plastica": {"icon": "mdi:bottle-soda", "names": ["plastica", "metalli", "alluminio"]},
    "organico": {"icon": "mdi:leaf", "names": ["organico", "bioplastiche"]},
    "vetro": {"icon": "mdi:bottle-wine", "names": ["vetro"]},
    "indifferenziato": {"icon": "mdi:trash-can", "names": ["secco", "residuo", "indifferenziato"]}
}

def get_waste_type(title: str) -> Dict:
    """Determine waste type from event title"""
    title_lower = title.lower()
    for waste_type, config in WASTE_TYPES.items():
        if any(name in title_lower for name in config["names"]):
            return {"type": waste_type, "icon": config["icon"]}
    return {"type": "unknown", "icon": "mdi:delete", "title": title}

def parse_rrule_dates(fc_rdate: str) -> List[datetime]:
    """Parse the fc_rdate field containing comma-separated dates"""
    dates = []
    if not fc_rdate:
        return dates
    for date_str in fc_rdate.split(','):
        date_str = date_str.strip()
        if not date_str:
            continue
        try:
            if '/' in date_str:
                date_str = date_str.split('/')[0]
            dt = datetime.strptime(date_str, "%Y%m%dT%H%M%S")
            dates.append(dt)
        except ValueError as e:
            print(f"Warning: Could not parse date '{date_str}': {e}")
    return sorted(dates)

def parse_event_data(event_data) -> Dict:
    """Parse event data from dict or list formats"""
    if isinstance(event_data, list):
        return {
            "title": event_data[3] if len(event_data) > 3 else "",
            "fc_rdate": event_data[14] if len(event_data) > 14 else "",
            "color": event_data[18] if len(event_data) > 18 else "#666666"
        }
    else:
        return {
            "title": event_data.get("title", ""),
            "fc_rdate": event_data.get("fc_rdate", ""),
            "color": event_data.get("color", "#666666")
        }

def build_api_url(start: datetime, end: datetime) -> str:
    start_ts = int(start.timestamp())
    end_ts = int(end.timestamp())
    return f"https://www.asmaq.it/?rhc_action=get_calendar_events&post_type[]=events&start={start_ts}&end={end_ts}&rhc_shrink=0"

async def fetch_asm_data() -> Dict:
    """Fetch and cache ASM data dynamically"""
    now = datetime.now(ZoneInfo("Europe/Rome"))
    if cache["data"] and cache["last_update"] and (now - cache["last_update"]).seconds < cache["ttl"]:
        return cache["data"]

    start = now - timedelta(days=7)
    end = now + timedelta(days=90)
    url = build_api_url(start, end)

    try:
        print(f"Fetching ASM data from {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        cache["data"] = data
        cache["last_update"] = now
        return data
    except requests.RequestException as e:
        if cache["data"]:
            print(f"API failed, using cached data: {e}")
            return cache["data"]
        raise HTTPException(status_code=503, detail=f"Unable to fetch ASM API data: {e}")

def get_collections_for_date(data: Dict, target_date: datetime) -> List[Dict]:
    """Return collections for a specific date"""
    collections = []
    target_str = target_date.strftime("%Y-%m-%d")
    for event in data.get("EVENTS", []):
        parsed = parse_event_data(event)
        title, fc_rdate, color = parsed["title"], parsed["fc_rdate"], parsed["color"]
        if not title or not fc_rdate:
            continue
        for dt in parse_rrule_dates(fc_rdate):
            if dt.date() == target_date.date():
                waste_info = get_waste_type(title)
                collections.append({
                    "date": target_str,
                    "waste_type": waste_info["type"],
                    "title": title,
                    "icon": waste_info["icon"],
                    "color": color,
                    "collection_date": dt.isoformat()
                })
                break
    return collections

@app.get("/")
async def root():
    return {
        "service": "ASM L'Aquila Waste Collection Bridge",
        "version": "1.1.0",
        "endpoints": {
            "/waste-schedule/{date}": "Get collection for specific date (YYYY-MM-DD)",
            "/waste-schedule/today": "Get today's collection",
            "/waste-schedule/tomorrow": "Get tomorrow's collection",
            "/health": "Health check",
            "/debug/events": "Raw event data"
        }
    }

@app.get("/health")
async def health_check():
    '''Health check endpoint'''
    try:
        data = await fetch_asm_data()
        return {
            "status": "healthy",
            "last_update": cache["last_update"].isoformat() if cache["last_update"] else None,
            "events_count": len(data.get("EVENTS", []))
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {e}")

@app.get("/waste-schedule/today")
async def get_today_schedule():
    '''Get waste collection schedule for today'''
    today = datetime.now(ZoneInfo("Europe/Rome")).replace(hour=0, minute=0, second=0, microsecond=0)
    data = await fetch_asm_data()
    collections = get_collections_for_date(data, today)
    return {"date": today.strftime("%Y-%m-%d"), "collections": collections, "count": len(collections)}

@app.get("/waste-schedule/tomorrow")
async def get_tomorrow_schedule():
    '''Get waste collection schedule for tomorrow'''
    tomorrow = (datetime.now(ZoneInfo("Europe/Rome")) + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    data = await fetch_asm_data()
    collections = get_collections_for_date(data, tomorrow)
    return {"date": tomorrow.strftime("%Y-%m-%d"), "collections": collections, "count": len(collections)}

@app.get("/waste-schedule/{date}")
async def get_schedule_for_date(date: str):
    '''Get waste collection schedule for a specific date (YYYY-MM-DD)'''
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").replace(hour=0, minute=0, second=0, microsecond=0)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    data = await fetch_asm_data()
    collections = get_collections_for_date(data, target_date)
    return {"date": date, "collections": collections, "count": len(collections)}


if __name__ == "__main__":
    print("Starting ASM L'Aquila Bridge...")
    uvicorn.run("asm_bridge:app", host="0.0.0.0", port=8000, reload=True)
