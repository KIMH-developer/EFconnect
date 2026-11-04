from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/shares", tags=["shares"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "shares is not implemented yet")
