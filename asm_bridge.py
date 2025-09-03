#!/usr/bin/env python3

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import requests
from datetime import datetime, timedelta
from typing import List, Dict
import uvicorn
import asyncio
import json
from aiocache import cached, Cache

app = FastAPI(
    title="ASM L'Aquila Waste Collection Bridge",
    description="Bridge API for ASM L'Aquila waste",
    version="0.2"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Waste type mapping
WASTE_TYPES = {
    "carta": {"icon": "mdi:newspaper", "names": ["carta", "cartone", "tetra pak"]},
    "plastica": {"icon": "mdi:bottle-soda", "names": ["plastica", "metalli", "alluminio"]},
    "organico": {"icon": "mdi:leaf", "names": ["organico", "bioplastiche"]},
    "vetro": {"icon": "mdi:bottle-wine", "names": ["vetro"]},
    "indifferenziato": {"icon": "mdi:trash-can", "names": ["secco", "residuo", "indifferenziato"]}
}

def get_waste_type(title: str) -> Dict:
    title_lower = title.lower()
    for waste_type, config in WASTE_TYPES.items():
        if any(name in title_lower for name in config["names"]):
            return {"type": waste_type, "icon": config["icon"]}
    return {"type": "unknown", "icon": "mdi:delete", "title": title}

def parse_rrule_dates(fc_rdate: str) -> List[datetime]:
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

# --------------------------
# Async cached ASM fetch
# --------------------------
@cached(ttl=3600*8, cache=Cache.MEMORY)
async def fetch_asm_data() -> Dict:
    loop = asyncio.get_event_loop()
    start = datetime.now() - timedelta(days=7)
    end = datetime.now() + timedelta(days=90)
    url = build_api_url(start, end)

    def sync_fetch():
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()

    try:
        return await loop.run_in_executor(None, sync_fetch)
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Unable to fetch ASM API data: {e}")

# --------------------------
# Collections per date
# --------------------------
async def get_collections_for_date(date_str: str, events_json: str) -> List[Dict]:
    target_date = datetime.strptime(date_str, "%Y-%m-%d")
    data = json.loads(events_json)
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

# --------------------------
# FastAPI Endpoints
# --------------------------
@app.get("/")
async def root():
    return {
        "service": "ASM L'Aquila Waste Collection Bridge",
        "version": "1.2.0",
    }

@app.get("/health")
async def health_check():
    data = await fetch_asm_data()
    return {
        "status": "healthy",
        "events_count": len(data.get("EVENTS", []))
    }

@app.get("/waste-schedule/{date}")
async def get_schedule_for_date(date: str):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    data = await fetch_asm_data()
    events_json = json.dumps(data)
    collections = await get_collections_for_date(date, events_json)
    return {"date": date, "collections": collections, "count": len(collections)}

@app.get("/waste-schedule/today")
async def get_today_schedule():
    today = datetime.now().strftime("%Y-%m-%d")
    data = await fetch_asm_data()
    events_json = json.dumps(data)
    collections = await get_collections_for_date(today, events_json)
    return {"date": today, "collections": collections, "count": len(collections)}

@app.get("/waste-schedule/tomorrow")
async def get_tomorrow_schedule():
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    data = await fetch_asm_data()
    events_json = json.dumps(data)
    collections = await get_collections_for_date(tomorrow, events_json)
    return {"date": tomorrow, "collections": collections, "count": len(collections)}

@app.get("/debug/events")
async def debug_events(contains: str = Query(None, description="Filter events by title substring")):
    data = await fetch_asm_data()
    events = data.get("EVENTS", [])
    if contains:
        events = [e for e in events if contains.lower() in (e.get("title", "") if isinstance(e, dict) else str(e))]
    return {"total_events": len(events), "sample_events": events[:5] if events else []}

if __name__ == "__main__":
    print("Starting ASM L'Aquila Bridge...")
    uvicorn.run("asm_bridge:app", host="0.0.0.0", port=8000, reload=True)
