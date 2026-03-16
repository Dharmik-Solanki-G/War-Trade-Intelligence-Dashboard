from sqlalchemy import select
from db.database import async_session_maker
from models.conflict import ConflictEvent
from models.asset_correlations import AssetCorrelation
from models.asset import AssetSignal

async def correlate_assets(event: ConflictEvent, ai_output: dict = None) -> list[dict]:
    """
    Maps conflict events to assets using hardcoded correlations and AI enrichment.
    """
    affected = []
    
    # 1. Load Hardcoded Correlations from DB
    async with async_session_maker() as session:
        # Simple regional mapping logic
        region_query = "Any Major Escalation"
        if "middle east" in event.country_name.lower():
            region_query = "Middle East Escalation"
        elif event.country_code in ["UA", "RU", "BY"]:
            region_query = "Eastern Europe / Russia-Ukraine"
        elif event.country_code in ["TW", "CN", "JP"]:
            region_query = "Taiwan Strait Tension"
        
        q = select(AssetCorrelation).where(
            (AssetCorrelation.region_type == region_query) | 
            (AssetCorrelation.region_type == "Any Major Escalation")
        )
        result = await session.execute(q)
        correlations = result.scalars().all()
        
        for c in correlations:
            affected.append({
                "ticker": c.ticker,
                "direction": c.direction.lower(),
                "magnitude": c.weight,
                "reason": f"Baseline correlation for {c.region_type}",
                "asset_class": "unknown" # To be refined
            })
            
    # 2. Merge with AI Output (AI takes priority for same tickers)
    if ai_output and "affected_assets" in ai_output:
        ai_assets = ai_output["affected_assets"]
        ticker_map = {a["ticker"]: a for a in affected}
        
        for ai_a in ai_assets:
            ticker_map[ai_a["ticker"]] = ai_a
            
        affected = list(ticker_map.values())
        
    return affected
