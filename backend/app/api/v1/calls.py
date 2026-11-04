from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/calls", tags=["calls"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "calls is not implemented yet")
