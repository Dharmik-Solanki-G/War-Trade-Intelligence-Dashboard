import feedparser
import httpx
from datetime import datetime
from loguru import logger
from db.database import async_session_maker
from models.conflict import ConflictEvent
from utils.geo import find_country_code, get_lat_lon, get_country_name

UNOCHA_RSS_URL = "https://reliefweb.int/updates/rss.xml"

async def fetch_unocha_events():
    """
    Parses UN OCHA ReliefWeb RSS feed for humanitarian alerts.
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(UNOCHA_RSS_URL)
            feed = feedparser.parse(resp.text)
            
            conflict_keywords = ["conflict", "attack", "military", "war", "crisis", "escalation"]
            
            async with async_session_maker() as session:
                for entry in feed.entries:
                    text = f"{entry.title} {entry.summary}"
                    if not any(k in text.lower() for k in conflict_keywords):
                        continue
                    
                    country_code = find_country_code(text)
                    if not country_code:
                        continue
                    
                    lat, lon = get_lat_lon(country_code)
                    if lat is None:
                        continue
                    
                    event = ConflictEvent(
                        source="UNOCHA",
                        source_id=f"unocha_{entry.id}",
                        title=entry.title,
                        description=entry.summary[:1000],
                        country_code=country_code,
                        country_name=get_country_name(country_code),
                        latitude=lat,
                        longitude=lon,
                        severity=3,
                        risk_score=0.0,
                        event_type="armed_conflict",
                        affected_assets=[],
                        analyst_note="",
                        escalation_likelihood=0.0,
                        raw_data={"link": entry.link},
                        event_date=datetime(*entry.published_parsed[:6]),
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
        logger.exception(f"Error in UNOCHA ingestion: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(fetch_unocha_events())
