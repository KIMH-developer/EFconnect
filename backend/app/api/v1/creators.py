from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/creators", tags=["creators"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "creators is not implemented yet")
