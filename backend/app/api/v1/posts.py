from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import oid, ser

router = APIRouter(prefix="/posts", tags=["posts"])


class PostIn(BaseModel):
    kind: Literal["post", "reel", "story"] = "post"
    caption: str = Field("", max_length=2200)
    media_urls: list[str] = Field(default_factory=list, max_length=10)


@router.post("", status_code=201)
async def create_post(body: PostIn, user=Depends(get_current_user), db=Depends(get_db)):
    tags = sorted({w[1:].lower() for w in body.caption.split() if w.startswith("#") and len(w) > 1})
    doc = {
        "author_id": user["_id"],
        "kind": body.kind,
        "caption": body.caption,
        "media_urls": body.media_urls,
        "hashtags": tags,
        "like_count": 0,
        "comment_count": 0,
        "created_at": datetime.now(timezone.utc),
    }
    res = await db.posts.insert_one(doc)
    doc["_id"] = res.inserted_id
    return ser(doc)


@router.get("/{post_id}")
async def get_post(post_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    doc = await db.posts.find_one({"_id": oid(post_id)})
    if not doc:
        raise HTTPException(404, "Post not found")
    return ser(doc)
