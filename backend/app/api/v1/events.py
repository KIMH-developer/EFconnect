from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "events is not implemented yet")
