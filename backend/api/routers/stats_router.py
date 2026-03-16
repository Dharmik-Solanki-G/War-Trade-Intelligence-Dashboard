from fastapi import APIRouter
from sqlalchemy import select, func
from db.database import async_session_maker
from models.conflict import ConflictEvent
from datetime import datetime, timedelta

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/summary")
async def get_summary_stats():
    async with async_session_maker() as session:
        # Total active events
        q_count = select(func.count(ConflictEvent.id))
        count = (await session.execute(q_count)).scalar()
        
        # Max risk score
        q_max = select(func.max(ConflictEvent.risk_score))
        max_risk = (await session.execute(q_max)).scalar() or 0.0
        
        # Regional distribution
        q_reg = select(ConflictEvent.country_name, func.count(ConflictEvent.id)).group_by(ConflictEvent.country_name)
        reg_result = await session.execute(q_reg)
        distribution = {row[0]: row[1] for row in reg_result.all()}
        
        return {
            "total_events": count,
            "global_risk_index": max_risk,
            "regional_distribution": distribution,
            "system_status": "operational",
            "last_updated": datetime.utcnow().isoformat()
        }
