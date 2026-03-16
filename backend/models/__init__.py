from .asset_correlations import AssetCorrelation
import os
import sys

# Update sys.path to include the root directory for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.database import Base
from models.conflict import ConflictEvent
from models.asset import AssetSignal
from models.alert import AlertRule

# Add Country model for Phase 1 Requirement
from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column

class Country(Base):
    __tablename__ = "countries"
    code: Mapped[str] = mapped_column(String, primary_key=True) # ISO alpha-2
    name: Mapped[str] = mapped_column(String)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)

__all__ = ["Base", "ConflictEvent", "AssetSignal", "AlertRule", "Country", "AssetCorrelation"]
