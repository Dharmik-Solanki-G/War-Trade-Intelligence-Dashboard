import uuid
from datetime import datetime
from sqlalchemy import UUID, Float, String, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from db.database import Base

class AssetSignal(Base):
    __tablename__ = "asset_signals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticker: Mapped[str] = mapped_column(String, unique=True)                # e.g. 'CL=F', 'GLD', 'NVDA'
    asset_name: Mapped[str] = mapped_column(String)            # e.g. 'Crude Oil Futures'
    asset_class: Mapped[str] = mapped_column(String)           # 'commodity'|'equity'|'etf'|'currency'|'crypto'
    current_price: Mapped[float] = mapped_column(Float)
    price_change_pct: Mapped[float] = mapped_column(Float)
    war_correlation_score: Mapped[float] = mapped_column(Float)   # 0–100: how war-driven this move is
    signal_direction: Mapped[str] = mapped_column(String)      # 'bullish'|'bearish'|'neutral'
    trigger_conflict_ids: Mapped[list] = mapped_column(JSON)  # JSON array of conflict UUIDs
    price_history_24h: Mapped[list] = mapped_column(JSON)    # JSON array: [{timestamp, price}] 20 data points
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
