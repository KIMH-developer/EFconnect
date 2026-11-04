from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/moderation", tags=["moderation"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "moderation is not implemented yet")
