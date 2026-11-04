from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "accounts is not implemented yet")
