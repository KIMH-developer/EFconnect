from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/saves", tags=["saves"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "saves is not implemented yet")
