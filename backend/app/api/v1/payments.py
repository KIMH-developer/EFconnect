from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "payments is not implemented yet")
