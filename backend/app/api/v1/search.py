from fastapi import APIRouter, Depends, Query
from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import ser

router = APIRouter(prefix="/search", tags=["search"])

@router.get("")
async def search(q: str = Query(min_length=1, max_length=80), kind: str = Query("all", pattern="^(all|users|posts|reels|hashtags)$"), limit: int = Query(20, ge=1, le=50), user=Depends(get_current_user), db=Depends(get_db)):
    term = q.strip()
    out = {}
    if kind in ("all", "users"):
        users = await db.users.find({"status": "active", "$or": [{"username": {"$regex": term, "$options": "i"}}, {"display_name": {"$regex": term, "$options": "i"}}]}, {"password_hash": 0, "email": 0, "date_of_birth": 0}).limit(limit).to_list(limit)
        out["users"] = [ser(x) for x in users]
    if kind in ("all", "posts", "reels", "hashtags"):
        query = {"kind": "reel"} if kind == "reels" else {}
        if kind == "hashtags": query["hashtags"] = term.lstrip("#").lower()
        else: query["caption"] = {"$regex": term, "$options": "i"}
        posts = await db.posts.find(query).sort("_id", -1).limit(limit).to_list(limit)
        out["posts"] = [ser(x) for x in posts]
    return out
