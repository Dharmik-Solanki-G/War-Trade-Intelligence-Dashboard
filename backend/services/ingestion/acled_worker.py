import httpx
from datetime import datetime, timedelta
from loguru import logger
from db.database import async_session_maker
from models.conflict import ConflictEvent
from config import settings
from utils.geo import get_country_name

ACLED_API_URL = "https://api.acleddata.com/acled/read"

async def fetch_acled_events():
    """
    Fetches the latest ACLED armed conflict events.
    """
    if not settings.ACLED_API_KEY or settings.ACLED_API_KEY == "your_acled_key":
        logger.warning("ACLED API key not set, skipping worker")
        return

    try:
        # Filter for last 7 days as per PRD
        date_from = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        params = {
            "key": settings.ACLED_API_KEY,
            "email": settings.ACLED_EMAIL,
            "event_date": date_from,
            "event_date_where": ">=",
            "limit": 100
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(ACLED_API_URL, params=params)
            data = resp.json()
            
            if data.get("status") != 200:
                logger.error(f"ACLED error: {data.get('message')}")
                return
            
            events = data.get("data", [])
            
            async with async_session_maker() as session:
                for ev in events:
                    # Map ACLED event_type to our taxonomy
                    # ACLED types: "Battles", "Explosions/Remote violence", "Violence against civilians", etc.
                    acled_type = ev.get("event_type", "").lower()
                    our_type = "armed_conflict"
                    if "protest" in acled_type:
                        our_type = "protest"
                    
                    event = ConflictEvent(
                        source="ACLED",
                        source_id=f"acled_{ev.get('event_id_cnty')}",
                        title=f"{ev.get('event_type')}: {ev.get('actor1')} vs {ev.get('actor2')}",
                        description=ev.get("notes", ""),
                        country_code=ev.get("iso2"),
                        country_name=get_country_name(ev.get("iso2")),
                        latitude=float(ev.get("latitude")),
                        longitude=float(ev.get("longitude")),
                        severity=4 if int(ev.get("fatalities", 0)) > 10 else 3,
                        risk_score=0.0,
                        event_type=our_type,
                        affected_assets=[],
                        analyst_note="",
                        escalation_likelihood=0.0,
                        raw_data=ev,
                        event_date=datetime.strptime(ev["event_date"], "%Y-%m-%d"),
                        ingested_at=datetime.utcnow()
                    )
                    
                    try:
                        async with session.begin_nested():
                            session.add(event)
                            await session.commit()
                    except Exception:
                        await session.rollback()
                
                await session.commit()
                
    except Exception as e:
        logger.exception(f"Error in ACLED ingestion: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(fetch_acled_events())
