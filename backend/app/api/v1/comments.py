from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.services.content_access import get_viewable_post
from app.utils.mongo import oid, ser

router = APIRouter(prefix="/posts", tags=["comments"])


class CommentIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    parent_id: str | None = None


@router.post("/{post_id}/comments", status_code=201)
async def add_comment(post_id: str, body: CommentIn, user=Depends(get_current_user), db=Depends(get_db)):
    pid = oid(post_id)
    await get_viewable_post(db, user, pid)
    doc = {
        "post_id": pid,
        "author_id": user["_id"],
        "text": body.text,
        "parent_id": oid(body.parent_id) if body.parent_id else None,
        "created_at": datetime.now(timezone.utc),
    }
    res = await db.comments.insert_one(doc)
    await db.posts.update_one({"_id": pid}, {"$inc": {"comment_count": 1}})
    doc["_id"] = res.inserted_id
    return ser(doc)


@router.get("/{post_id}/comments")
async def list_comments(post_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    pid = oid(post_id)
    await get_viewable_post(db, user, pid)
    docs = await db.comments.find({"post_id": pid}).sort("_id", 1).limit(100).to_list(100)
    return {"items": [ser(d) for d in docs]}
