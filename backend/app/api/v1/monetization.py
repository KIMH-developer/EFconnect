from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/monetization", tags=["monetization"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "monetization is not implemented yet")
