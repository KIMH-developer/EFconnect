"""Realtime WebSocket route placeholder."""
from fastapi import APIRouter
router = APIRouter(prefix="/realtime", tags=["realtime"])

@router.get("/health")
async def realtime_health():
    return {"feature": "realtime", "status": "scaffold"}
