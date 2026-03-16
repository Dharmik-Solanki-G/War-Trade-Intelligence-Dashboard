from fastapi import APIRouter, Depends
from sqlalchemy import select
from db.database import async_session_maker
from models.conflict import ConflictEvent
from typing import List

router = APIRouter(prefix="/conflicts", tags=["conflicts"])

@router.get("/")
async def get_conflicts(limit: int = 100):
    async with async_session_maker() as session:
        q = select(ConflictEvent).order_by(ConflictEvent.ingested_at.desc()).limit(limit)
        result = await session.execute(q)
        return result.scalars().all()

@router.get("/{conflict_id}")
async def get_conflict(conflict_id: str):
    async with async_session_maker() as session:
        q = select(ConflictEvent).where(ConflictEvent.id == conflict_id)
        result = await session.execute(q)
        return result.scalar_one_or_none()
