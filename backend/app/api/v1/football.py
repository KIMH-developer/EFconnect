from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/football", tags=["football"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "football is not implemented yet")
