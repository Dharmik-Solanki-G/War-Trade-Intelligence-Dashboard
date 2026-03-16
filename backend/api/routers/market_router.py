from fastapi import APIRouter
from sqlalchemy import select
from db.database import async_session_maker
from models.conflict import ConflictEvent

router = APIRouter(prefix="/market", tags=["market"])

@router.get("/impact")
async def get_market_impact():
    """
    Returns aggregated asset impact across all active conflicts.
    """
    async with async_session_maker() as session:
        q = select(ConflictEvent).where(ConflictEvent.risk_score > 50)
        result = await session.execute(q)
        events = result.scalars().all()
        
        impact_map = {}
        for ev in events:
            for asset in ev.affected_assets:
                ticker = asset["ticker"]
                if ticker not in impact_map:
                    impact_map[ticker] = {
                        "ticker": ticker,
                        "cumulative_impact": 0.0,
                        "sentiment": "neutral",
                        "sources": []
                    }
                
                impact_map[ticker]["cumulative_impact"] += asset["magnitude"]
                impact_map[ticker]["sources"].append(ev.title)
                # Naive sentiment aggregation
                if asset["direction"] == "up":
                    impact_map[ticker]["sentiment"] = "bullish" if impact_map[ticker]["sentiment"] != "destructive" else "volatile"
                else:
                    impact_map[ticker]["sentiment"] = "bearish"
        
        return list(impact_map.values())
