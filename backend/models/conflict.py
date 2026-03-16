import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import UUID, Float, String, Integer, Boolean, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from db.database import Base

class ConflictEvent(Base):
    __tablename__ = "conflict_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[str] = mapped_column(String)                # 'GDELT' | 'ACLED' | 'NewsAPI' | 'UNOCHA'
    source_id: Mapped[str] = mapped_column(String, unique=True) # Original ID from source (for deduplication)
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    country_code: Mapped[str] = mapped_column(String)          # ISO 3166-1 alpha-2
    country_name: Mapped[str] = mapped_column(String)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    severity: Mapped[int] = mapped_column(Integer)              # 1–5 (1=minor skirmish, 5=nuclear/catastrophic)
    risk_score: Mapped[float] = mapped_column(Float)          # 0.0–100.0 (NVIDIA NIM scored)
    event_type: Mapped[str] = mapped_column(String)            # 'armed_conflict'|'sanctions'|'protest'|'nuclear'|'cyber'
    affected_assets: Mapped[dict] = mapped_column(JSON)      # JSON: [{ticker, direction, magnitude, reason}]
    analyst_note: Mapped[str] = mapped_column(String)          # NVIDIA NIM generated analyst note (max 200 chars)
    escalation_likelihood: Mapped[float] = mapped_column(Float)  # 0.0–1.0
    raw_data: Mapped[dict] = mapped_column(JSON)             # Full raw payload from source
    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    event_date: Mapped[datetime] = mapped_column(DateTime)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    escalation_delta: Mapped[float] = mapped_column(Float, default=0.0)    # Change in risk_score since last update
