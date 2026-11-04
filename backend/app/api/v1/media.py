"""Media API route placeholder. TODO: implement authenticated upload endpoints."""
from fastapi import APIRouter
router = APIRouter(prefix="/media", tags=["media"])

@router.get("/health")
async def media_health():
    return {"feature": "media", "status": "scaffold"}
