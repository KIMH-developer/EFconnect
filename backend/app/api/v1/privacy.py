from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/privacy", tags=["privacy"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "privacy is not implemented yet")
