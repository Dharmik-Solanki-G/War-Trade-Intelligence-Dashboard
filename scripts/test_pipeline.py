import asyncio
import sys
import os
from loguru import logger

# Set up paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import async_session_maker
from models.conflict import ConflictEvent
from services.ingestion.gdelt_worker import fetch_gdelt_events
from services.ingestion.newsapi_worker import fetch_news_events
from services.ingestion.acled_worker import fetch_acled_events
from services.ingestion.unocha_worker import fetch_unocha_events

async def run_pipeline_test():
    logger.info("Starting Pipeline Smoke Test...")
    
    # Run workers in parallel
    tasks = [
        fetch_gdelt_events(),
        fetch_news_events(),
        fetch_acled_events(),
        fetch_unocha_events()
    ]
    
    await asyncio.gather(*tasks)
    
    # Check results in DB
    async with async_session_maker() as session:
        from sqlalchemy import select, func
        q = select(func.count(ConflictEvent.id))
        result = await session.execute(q)
        count = result.scalar()
        
        logger.info(f"Pipeline Test Complete. Total events in DB: {count}")
        
        if count >= 10:
            logger.success("CHECKPOINT PASSED: Minimum 10 events found.")
        else:
            logger.warning(f"CHECKPOINT FAILED: Only found {count} events. (Note: NewsAPI/ACLED keys might be missing)")
            
        # Verify lat/lon
        q_null = select(ConflictEvent).where((ConflictEvent.latitude == None) | (ConflictEvent.longitude == None))
        res_null = await session.execute(q_null)
        null_count = len(res_null.scalars().all())
        
        if null_count == 0:
            logger.success("CHECKPOINT PASSED: All events have coordinates.")
        else:
            logger.error(f"CHECKPOINT FAILED: {null_count} events missing coordinates.")

if __name__ == "__main__":
    asyncio.run(run_pipeline_test())
