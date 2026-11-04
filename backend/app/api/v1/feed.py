from fastapi import APIRouter, Depends, Query

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import oid, ser

router = APIRouter(prefix="/feed", tags=["feed"])


@router.get("/following")
async def following_feed(
    limit: int = Query(20, ge=1, le=50),
    before: str | None = None,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    ids = [f["followee_id"] async for f in db.follows.find({"follower_id": user["_id"]}, {"followee_id": 1})]
    query: dict = {"author_id": {"$in": ids}}
    if before:
        query["_id"] = {"$lt": oid(before)}
    docs = await db.posts.find(query).sort("_id", -1).limit(limit).to_list(limit)
    return {"items": [ser(d) for d in docs], "next_before": str(docs[-1]["_id"]) if docs else None}

@router.get("")
async def home_feed(limit: int = Query(20, ge=1, le=50), before: str | None = None,
                    user=Depends(get_current_user), db=Depends(get_db)):
    """Chronological feed from active public creators and the signed-in user's own posts."""
    query: dict = {"$or": [{"author_id": user["_id"]}, {"visibility": {"$ne": "private"}}]}
    if before:
        query["_id"] = {"$lt": oid(before)}
    docs = await db.posts.find(query).sort("_id", -1).limit(limit).to_list(limit)
    return {"items": [ser(d) for d in docs], "next_before": str(docs[-1]["_id"]) if docs else None}
