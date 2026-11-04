from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import ser

router = APIRouter(prefix="/reels", tags=["reels"])

class ReelIn(BaseModel):
    caption: str = Field("", max_length=2200)
    video_url: str = Field(min_length=8, max_length=2048)
    thumbnail_url: str | None = Field(None, max_length=2048)

@router.post("", status_code=201)
async def create_reel(body: ReelIn, user=Depends(get_current_user), db=Depends(get_db)):
    doc = {"author_id": user["_id"], "kind": "reel", "caption": body.caption,
           "media_urls": [body.video_url], "thumbnail_url": body.thumbnail_url,
           "like_count": 0, "comment_count": 0, "view_count": 0,
           "created_at": datetime.now(timezone.utc)}
    result = await db.posts.insert_one(doc); doc["_id"] = result.inserted_id
    return ser(doc)

@router.get("")
async def list_reels(limit: int = Query(20, ge=1, le=50), before: str | None = None,
                     user=Depends(get_current_user), db=Depends(get_db)):
    query = {"kind": "reel"}
    if before:
        from app.utils.mongo import oid
        query["_id"] = {"$lt": oid(before)}
    docs = await db.posts.find(query).sort("_id", -1).limit(limit).to_list(limit)
    return {"items": [ser(d) for d in docs], "next_before": str(docs[-1]["_id"]) if docs else None}
