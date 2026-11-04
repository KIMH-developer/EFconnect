"""Football communities API route placeholder."""
from fastapi import APIRouter
router = APIRouter(prefix="/communities", tags=["communities"])

@router.get("/health")
async def communities_health():
    return {"feature": "communities", "status": "scaffold"}
