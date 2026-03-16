import httpx
from datetime import datetime
from loguru import logger
from db.database import async_session_maker
from models.conflict import ConflictEvent
from config import settings
from utils.geo import find_country_code, get_lat_lon, get_country_name

NEWS_API_BASE = "https://newsapi.org/v2/everything"

async def fetch_news_events():
    """
    Polls NewsAPI for conflict-related news.
    """
    if not settings.NEWSAPI_KEY or settings.NEWSAPI_KEY == "your_newsapi_key":
        logger.warning("NewsAPI key not set, skipping worker")
        return

    try:
        query = "war OR conflict OR military OR sanctions OR escalation"
        params = {
            "q": query,
            "apiKey": settings.NEWSAPI_KEY,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 20
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(NEWS_API_BASE, params=params)
            data = resp.json()
            
            if data.get("status") != "ok":
                logger.error(f"NewsAPI error: {data.get('message')}")
                return
            
            articles = data.get("articles", [])
            
            async with async_session_maker() as session:
                for art in articles:
                    title = art.get("title", "")
                    description = art.get("description", "")
                    
                    # Naive geocoding
                    country_code = find_country_code(title + " " + description)
                    if not country_code:
                        continue
                    
                    lat, lon = get_lat_lon(country_code)
                    if lat is None:
                        continue
                    
                    event = ConflictEvent(
                        source="NewsAPI",
                        source_id=f"newsapi_{art.get('url')}",
                        title=title,
                        description=description[:500],
                        country_code=country_code,
                        country_name=get_country_name(country_code),
                        latitude=lat,
                        longitude=lon,
                        severity=2,
                        risk_score=0.0,
                        event_type="armed_conflict",
                        affected_assets=[],
                        analyst_note="",
                        escalation_likelihood=0.0,
                        raw_data=art,
                        event_date=datetime.fromisoformat(art["publishedAt"].replace("Z", "")),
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
        logger.exception(f"Error in NewsAPI ingestion: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(fetch_news_events())
