from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/pages", tags=["pages"])


@router.get("/status")
async def status():
    """Scaffold only. Returns 501 until this module is implemented."""
    raise HTTPException(501, "pages is not implemented yet")
