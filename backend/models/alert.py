import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import UUID, Float, String, JSON, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from db.database import Base

class AlertRule(Base):
    __tablename__ = "alert_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String)
    rule_type: Mapped[str] = mapped_column(String)             # 'region_risk'|'asset_move'|'severity_spike'
    country_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    ticker: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    threshold: Mapped[float] = mapped_column(Float)           # risk_score or price_change_pct threshold
    direction: Mapped[str] = mapped_column(String)             # 'above'|'below'
    channels: Mapped[list] = mapped_column(JSON)             # JSON: ['telegram','email','slack']
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_triggered_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
