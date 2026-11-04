from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from pymongo.errors import DuplicateKeyError

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import ser

router = APIRouter(prefix="/profiles", tags=["profiles"])
HIDDEN = {"password_hash": 0, "email": 0, "date_of_birth": 0}


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(None, max_length=60)
    bio: str | None = Field(None, max_length=300)
    website: str | None = Field(None, max_length=200)
    is_private: bool | None = None


@router.patch("/me")
async def update_me(body: ProfileUpdate, user=Depends(get_current_user), db=Depends(get_db)):
    changes = body.model_dump(exclude_none=True)
    if changes:
        await db.users.update_one({"_id": user["_id"]}, {"$set": changes})
    fresh = await db.users.find_one({"_id": user["_id"]}, HIDDEN)
    return ser(fresh)


@router.get("/{username}")
async def get_profile(username: str, viewer=Depends(get_current_user), db=Depends(get_db)):
    u = await db.users.find_one({"username": username.lower(), "status": "active"}, HIDDEN)
    if not u:
        raise HTTPException(404, "Profile not found")
    out = ser(u)
    out["followers"] = await db.follows.count_documents({"followee_id": u["_id"]})
    out["following"] = await db.follows.count_documents({"follower_id": u["_id"]})
    out["posts"] = await db.posts.count_documents({"author_id": u["_id"]})
    out["is_following"] = bool(
        await db.follows.find_one({"follower_id": viewer["_id"], "followee_id": u["_id"]})
    )
    # TODO: hide posts for private accounts unless the viewer is an approved follower.
    return out


@router.post("/{username}/follow", status_code=204, response_class=Response)
async def follow(username: str, user=Depends(get_current_user), db=Depends(get_db)):
    target = await db.users.find_one({"username": username.lower()}, {"_id": 1})
    if not target:
        raise HTTPException(404, "Profile not found")
    if target["_id"] == user["_id"]:
        raise HTTPException(422, "You cannot follow yourself")
    try:
        await db.follows.insert_one(
            {"follower_id": user["_id"], "followee_id": target["_id"],
             "created_at": datetime.now(timezone.utc)}
        )
    except DuplicateKeyError:
        pass
    return Response(status_code=204)


@router.delete("/{username}/follow", status_code=204, response_class=Response)
async def unfollow(username: str, user=Depends(get_current_user), db=Depends(get_db)):
    target = await db.users.find_one({"username": username.lower()}, {"_id": 1})
    if target:
        await db.follows.delete_one({"follower_id": user["_id"], "followee_id": target["_id"]})
    return Response(status_code=204)
