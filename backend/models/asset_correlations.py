from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column
from db.database import Base

class AssetCorrelation(Base):
    __tablename__ = "asset_correlations"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    region_type: Mapped[str] = mapped_column(String)
    ticker: Mapped[str] = mapped_column(String)
    direction: Mapped[str] = mapped_column(String)
    weight: Mapped[float] = mapped_column(Float)
