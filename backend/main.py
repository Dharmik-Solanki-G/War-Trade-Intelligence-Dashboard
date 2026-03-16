import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from loguru import logger
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import settings
from db.database import async_session_maker
from models.conflict import ConflictEvent
from services.ingestion.gdelt_worker import fetch_gdelt_events
from services.ingestion.newsapi_worker import fetch_news_events
from services.ingestion.acled_worker import fetch_acled_events
from services.ingestion.unocha_worker import fetch_unocha_events
from services.scoring.risk_engine import calculate_regional_risk_score
from services.scoring.nvidia_scorer import score_conflict_event
from services.scoring.asset_correlator import correlate_assets
from services.websocket_manager import manager
from api.routers import conflict_router, stats_router, alert_router, market_router

app = FastAPI(title="War Trade Intelligence Dashboard")

app.include_router(conflict_router.router, prefix="/api")
app.include_router(stats_router.router, prefix="/api")
app.include_router(alert_router.router, prefix="/api")
app.include_router(market_router.router, prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

async def process_new_events():
    """ Orchestrates the ingestion → scoring → broadcast pipeline. """
    logger.info("Starting ingestion cycle...")
    
    # 1. Fetch from all sources
    await asyncio.gather(
        fetch_gdelt_events(),
        fetch_news_events(),
        fetch_acled_events(),
        fetch_unocha_events()
    )
    
    # 2. Score unscored events
    async with async_session_maker() as session:
        # Get events with risk_score = 0.0 (unscored)
        q = select(ConflictEvent).where(ConflictEvent.risk_score == 0.0)
        result = await session.execute(q)
        unscored_events = result.scalars().all()
        
        for event in unscored_events:
            logger.info(f"Scoring event: {event.title}")
            
            # Regional score baseline
            # Actually, calculate_regional_risk_score expects a list of events in a zone.
            # For now, we'll just use the single event to get a baseline.
            regional_score = calculate_regional_risk_score([event])
            
            # AI Scoring enrichment
            ai_data = await score_conflict_event(event.__dict__)
            
            # Merge scores (AI takes priority for specifics)
            event.risk_score = ai_data.get("risk_score", regional_score)
            event.severity = ai_data.get("severity", event.severity)
            event.event_type = ai_data.get("event_type", event.event_type)
            event.analyst_note = ai_data.get("analyst_note", "")
            event.escalation_likelihood = ai_data.get("escalation_likelihood", 0.0)
            
            # Asset Correlations
            event.affected_assets = await correlate_assets(event, ai_data)
            
            # Update DB
            session.add(event)
            
            # Broadcast update via WS
            await manager.broadcast("conflict_update", {
                "conflict_id": str(event.id),
                "country_code": event.country_code,
                "lat": event.latitude,
                "lon": event.longitude,
                "risk_score": event.risk_score,
                "severity": event.severity,
                "affected_assets": event.affected_assets
            })
            
            # Broadcast to event feed
            await manager.broadcast("event_feed_item", {
                "id": str(event.id),
                "title": event.title,
                "source": event.source,
                "country": event.country_name,
                "timestamp": event.event_date.isoformat(),
                "risk_score": event.risk_score
            })
            
        await session.commit()

@app.on_event("startup")
async def startup_event():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(process_new_events, 'interval', seconds=settings.INGESTION_INTERVAL_SECONDS)
    scheduler.start()
    logger.info("Scheduler started.")

@app.get("/api/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/ingest/trigger")
async def trigger_ingest():
    asyncio.create_task(process_new_events())
    return {"status": "ingestion triggered"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
