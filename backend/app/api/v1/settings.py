from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "settings is not implemented yet")
