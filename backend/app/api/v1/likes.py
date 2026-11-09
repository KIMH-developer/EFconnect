from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response
from pymongo.errors import DuplicateKeyError

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.services.content_access import get_viewable_post
from app.utils.mongo import oid

router = APIRouter(prefix="/posts", tags=["likes"])


@router.post("/{post_id}/like", status_code=204, response_class=Response)
async def like(post_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    pid = oid(post_id)
    await get_viewable_post(db, user, pid)
    try:
        await db.likes.insert_one({"user_id": user["_id"], "post_id": pid, "created_at": datetime.now(timezone.utc)})
    except DuplicateKeyError:
        return Response(status_code=204)
    await db.posts.update_one({"_id": pid}, {"$inc": {"like_count": 1}})
    return Response(status_code=204)


@router.delete("/{post_id}/like", status_code=204, response_class=Response)
async def unlike(post_id: str, user=Depends(get_current_user), db=Depends(get_db)):
    pid = oid(post_id)
    await get_viewable_post(db, user, pid)
    res = await db.likes.delete_one({"user_id": user["_id"], "post_id": pid})
    if res.deleted_count:
        await db.posts.update_one({"_id": pid}, {"$inc": {"like_count": -1}})
    return Response(status_code=204)
