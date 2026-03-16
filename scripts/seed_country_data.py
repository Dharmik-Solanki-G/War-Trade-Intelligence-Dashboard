import asyncio
import sys
import os

# Set up paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import async_session_maker, engine
from models import Country
from utils.geo import GEO_DATA

async def seed_countries():
    print(f"Seeding {len(GEO_DATA)} countries...")
    async with async_session_maker() as session:
        async with session.begin():
            for code, data in GEO_DATA.items():
                country = Country(
                    code=code,
                    name=data["name"],
                    latitude=data["lat"],
                    longitude=data["lon"]
                )
                await session.merge(country)
            await session.commit()
    print("Country seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed_countries())
