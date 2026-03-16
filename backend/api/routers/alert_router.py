from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import select
from db.database import async_session_maker
from models.alert import AlertRule

router = APIRouter(prefix="/alerts", tags=["alerts"])

class AlertCreate(BaseModel):
    name: str
    condition_type: str
    threshold: float
    asset_ticker: str = None
    email_notification: bool = True

@router.get("/")
async def get_alerts():
    async with async_session_maker() as session:
        q = select(AlertRule)
        result = await session.execute(q)
        return result.scalars().all()

@router.post("/")
async def create_alert(alert: AlertCreate):
    async with async_session_maker() as session:
        new_alert = AlertRule(
            name=alert.name,
            condition_type=alert.condition_type,
            threshold=alert.threshold,
            asset_ticker=alert.asset_ticker,
            is_active=True
        )
        session.add(new_alert)
        await session.commit()
        return new_alert
