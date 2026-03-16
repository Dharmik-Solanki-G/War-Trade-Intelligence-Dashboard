import httpx
import pandas as pd
import io
import zipfile
from datetime import datetime
from loguru import logger
from db.database import async_session_maker
from models.conflict import ConflictEvent
from utils.geo import find_country_code, get_lat_lon, get_country_name

GDELT_LAST_UPDATE_URL = "http://data.gdeltproject.org/gdeltv2/lastupdate.txt"

async def fetch_gdelt_events():
    """
    Fetches the latest GDELT GKG v2 events and parses them.
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(GDELT_LAST_UPDATE_URL)
            lines = resp.text.strip().split("\n")
            if len(lines) < 3:
                logger.error("GDELT lastupdate.txt format invalid")
                return

            # Line 3 is the GKG file
            gkg_line = lines[2]
            parts = gkg_line.split(" ")
            if len(parts) < 3:
                return
            
            gkg_url = parts[2]
            logger.info(f"Fetching GDELT GKG from {gkg_url}")
            
            zip_resp = await client.get(gkg_url)
            with zipfile.ZipFile(io.BytesIO(zip_resp.content)) as z:
                csv_file = z.namelist()[0]
                with z.open(csv_file) as f:
                    # GKG v2 columns: GKGRECORDID, DATE, SOURCEURL, ...
                    # We use pandas for easier parsing albeit memory intensive. 
                    # For production, a streaming parser is preferred.
                    df = pd.read_csv(f, sep="\t", header=None, usecols=[0, 1, 3, 4, 7, 9, 15], 
                                     names=["id", "date", "source_url", "sources", "themes", "locations", "tone"])
        
        # Filter for conflict themes
        conflict_keywords = ["WAR", "CONFLICT", "REBEL", "MILITARY", "ATTACK", "EXPLOSION"]
        df["is_conflict"] = df["themes"].fillna("").apply(lambda x: any(k in x for k in conflict_keywords))
        conflicts = df[df["is_conflict"]].head(20) # Limit for demo purposes

        async with async_session_maker() as session:
            for _, row in conflicts.iterrows():
                # Location parsing (GDELT format: type#name#country#adm1#lat#lon#id)
                locs = str(row["locations"]).split(";")
                if not locs or locs[0] == "nan":
                    continue
                
                # Take first location
                loc_parts = locs[0].split("#")
                if len(loc_parts) < 6:
                    continue
                
                try:
                    lat = float(loc_parts[4])
                    lon = float(loc_parts[5])
                    country_code = loc_parts[2]
                except (ValueError, IndexError):
                    continue

                # Improved Title Generation from Themes
                themes = str(row["themes"]).split(";")
                top_theme = next((t for t in themes if any(k in t for k in conflict_keywords)), themes[0]) if themes else "Conflict"
                clean_theme = top_theme.replace("_", " ").title()
                
                event = ConflictEvent(
                    source="GDELT",
                    source_id=row["id"],
                    title=f"{clean_theme} in {get_country_name(country_code)}",
                    description=f"Automated intelligence detected activity categorized under {', '.join(themes[:3])}. Sources indicate potential market volatility in the region.",
                    country_code=country_code,
                    country_name=get_country_name(country_code),
                    latitude=lat,
                    longitude=lon,
                    severity=3, # Default severity, will be refined by risk engine
                    risk_score=0.0,
                    event_type="armed_conflict",
                    affected_assets=[],
                    analyst_note="",
                    escalation_likelihood=0.0,
                    raw_data={
                        "tone": row["tone"],
                        "themes": row["themes"],
                        "source_url": row["source_url"]
                    },
                    event_date=datetime.strptime(str(row["date"]), "%Y%m%d%H%M%S"),
                    ingested_at=datetime.utcnow()
                )
                
                try:
                    async with session.begin_nested():
                        session.add(event)
                        await session.commit()
                except Exception:
                    await session.rollback() # Likely duplicate source_id
            
            await session.commit()
            
    except Exception as e:
        logger.exception(f"Error in GDELT ingestion: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(fetch_gdelt_events())
