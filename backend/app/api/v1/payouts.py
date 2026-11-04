from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/payouts", tags=["payouts"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "payouts is not implemented yet")
