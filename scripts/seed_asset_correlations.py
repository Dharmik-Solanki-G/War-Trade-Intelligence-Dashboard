import asyncio
import sys
import os

# Set up paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import async_session_maker
from models.asset_correlations import AssetCorrelation

# Exactly as in Section 4.3 of PRD
CORRELATIONS = [
    {"region_type": "Middle East Escalation", "ticker": "CL=F", "direction": "UP", "weight": 0.95},
    {"region_type": "Middle East Escalation", "ticker": "BZ=F", "direction": "UP", "weight": 0.95},
    {"region_type": "Middle East Escalation", "ticker": "USO", "direction": "UP", "weight": 0.95},
    {"region_type": "Middle East Escalation", "ticker": "XOM", "direction": "UP", "weight": 0.95},
    {"region_type": "Middle East Escalation", "ticker": "CVX", "direction": "UP", "weight": 0.95},
    {"region_type": "Middle East Escalation", "ticker": "UAL", "direction": "DOWN", "weight": 0.75},
    {"region_type": "Middle East Escalation", "ticker": "DAL", "direction": "DOWN", "weight": 0.75},
    {"region_type": "Middle East Escalation", "ticker": "AAL", "direction": "DOWN", "weight": 0.75},
    {"region_type": "Middle East Escalation", "ticker": "SPY", "direction": "DOWN", "weight": 0.75},
    {"region_type": "Eastern Europe / Russia-Ukraine", "ticker": "NG=F", "direction": "UP", "weight": 0.90},
    {"region_type": "Eastern Europe / Russia-Ukraine", "ticker": "ZW=F", "direction": "UP", "weight": 0.90},
    {"region_type": "Eastern Europe / Russia-Ukraine", "ticker": "CORN", "direction": "UP", "weight": 0.90},
    {"region_type": "Eastern Europe / Russia-Ukraine", "ticker": "EUFN", "direction": "DOWN", "weight": 0.70},
    {"region_type": "Eastern Europe / Russia-Ukraine", "ticker": "EUR/USD", "direction": "DOWN", "weight": 0.70},
    {"region_type": "Taiwan Strait Tension", "ticker": "NVDA", "direction": "DOWN", "weight": 0.85},
    {"region_type": "Taiwan Strait Tension", "ticker": "TSM", "direction": "DOWN", "weight": 0.85},
    {"region_type": "Taiwan Strait Tension", "ticker": "SOXX", "direction": "DOWN", "weight": 0.85},
    {"region_type": "Taiwan Strait Tension", "ticker": "QQQ", "direction": "DOWN", "weight": 0.85},
    {"region_type": "Taiwan Strait Tension", "ticker": "ITA", "direction": "UP", "weight": 0.80},
    {"region_type": "Taiwan Strait Tension", "ticker": "XAR", "direction": "UP", "weight": 0.80},
    {"region_type": "Taiwan Strait Tension", "ticker": "LMT", "direction": "UP", "weight": 0.80},
    {"region_type": "Africa Civil Conflict", "ticker": "LIT", "direction": "UP", "weight": 0.65},
    {"region_type": "Africa Civil Conflict", "ticker": "GLD", "direction": "UP", "weight": 0.65},
    {"region_type": "Africa Civil Conflict", "ticker": "GC=F", "direction": "UP", "weight": 0.65},
    {"region_type": "South China Sea Tension", "ticker": "BDRY", "direction": "DOWN", "weight": 0.60},
    {"region_type": "Any Major Escalation", "ticker": "GC=F", "direction": "UP", "weight": 0.88},
    {"region_type": "Any Major Escalation", "ticker": "GLD", "direction": "UP", "weight": 0.88},
    {"region_type": "Any Major Escalation", "ticker": "SI=F", "direction": "UP", "weight": 0.88},
    {"region_type": "Any Major Escalation", "ticker": "VIX", "direction": "UP", "weight": 0.92},
    {"region_type": "Any Major Escalation", "ticker": "SPY", "direction": "DOWN", "weight": 0.99}, # Proxy for Equities in Nuclear scenario
    {"region_type": "Sanctions Imposed", "ticker": "FX", "direction": "DOWN", "weight": 0.80}
]

async def seed_correlations():
    print(f"Seeding {len(CORRELATIONS)} asset correlations...")
    async with async_session_maker() as session:
        async with session.begin():
            for item in CORRELATIONS:
                corr = AssetCorrelation(
                    region_type=item["region_type"],
                    ticker=item["ticker"],
                    direction=item["direction"],
                    weight=item["weight"]
                )
                session.add(corr)
            await session.commit()
    print("Asset correlation seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed_correlations())
