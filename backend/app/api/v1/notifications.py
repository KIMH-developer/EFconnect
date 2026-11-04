from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "notifications is not implemented yet")
