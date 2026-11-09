from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.repositories.follow_request_repository import (
    approve_follow_request,
    cancel_follow_request,
    create_follow_request,
    list_incoming_requests,
    mark_follow_request_unfollowed,
    reject_follow_request,
)
from app.utils.mongo import oid, ser

router = APIRouter(prefix="/profiles", tags=["profiles"])
HIDDEN = {"password_hash": 0, "email": 0, "date_of_birth": 0}


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(None, max_length=60)
    bio: str | None = Field(None, max_length=300)
    website: str | None = Field(None, max_length=200)
    is_private: bool | None = None


@router.patch("/me")
async def update_me(
    body: ProfileUpdate,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    changes = body.model_dump(exclude_none=True)
    if changes:
        await db.users.update_one(
            {"_id": user["_id"]},
            {"$set": changes},
        )
    fresh = await db.users.find_one({"_id": user["_id"]}, HIDDEN)
    return ser(fresh)


@router.get("/follow-requests/incoming")
async def incoming_follow_requests(
    limit: int = Query(50, ge=1, le=100),
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    requests = await list_incoming_requests(db, user["_id"], limit)
    return {"requests": [ser(request) for request in requests]}


@router.post("/follow-requests/{request_id}/approve")
async def approve_request(
    request_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    approved = await approve_follow_request(
        db, oid(request_id), user["_id"]
    )
    if not approved:
        raise HTTPException(404, "Pending follow request not found")
    return {"status": "approved"}


@router.post("/follow-requests/{request_id}/reject")
async def reject_request(
    request_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    rejected = await reject_follow_request(
        db, oid(request_id), user["_id"]
    )
    if not rejected:
        raise HTTPException(404, "Pending follow request not found")
    return {"status": "rejected"}


@router.get("/{username}")
async def get_profile(
    username: str,
    viewer=Depends(get_current_user),
    db=Depends(get_db),
):
    profile = await db.users.find_one(
        {"username": username.lower(), "status": "active"},
        HIDDEN,
    )
    if not profile:
        raise HTTPException(404, "Profile not found")

    is_following = bool(await db.follows.find_one({
        "follower_id": viewer["_id"],
        "followee_id": profile["_id"],
    }))

    pending = await db.follow_requests.find_one({
        "requester_id": viewer["_id"],
        "target_id": profile["_id"],
        "status": "pending",
    })

    out = ser(profile)
    out["followers"] = await db.follows.count_documents({
        "followee_id": profile["_id"],
    })
    out["following"] = await db.follows.count_documents({
        "follower_id": profile["_id"],
    })
    out["posts"] = await db.posts.count_documents({
        "author_id": profile["_id"],
    })
    out["is_following"] = is_following
    out["has_pending_follow_request"] = bool(pending)
    out["follow_request_status"] = (
        "following" if is_following
        else "pending" if pending
        else None
    )
    return out


@router.post("/{username}/follow")
async def follow(
    username: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    target = await db.users.find_one(
        {"username": username.lower(), "status": "active"},
        {"_id": 1, "is_private": 1},
    )
    if not target:
        raise HTTPException(404, "Profile not found")

    if target["_id"] == user["_id"]:
        raise HTTPException(422, "You cannot follow yourself")

    existing = await db.follows.find_one({
        "follower_id": user["_id"],
        "followee_id": target["_id"],
    })
    if existing:
        return {"status": "following"}

    if target.get("is_private", False):
        try:
            await create_follow_request(db, user["_id"], target["_id"])
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        return {"status": "requested"}

    await db.follows.update_one(
        {
            "follower_id": user["_id"],
            "followee_id": target["_id"],
        },
        {
            "$setOnInsert": {
                "follower_id": user["_id"],
                "followee_id": target["_id"],
                "created_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )

    await cancel_follow_request(db, user["_id"], target["_id"])
    return {"status": "following"}


@router.delete("/{username}/follow", status_code=204, response_class=Response)
async def unfollow(
    username: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    target = await db.users.find_one(
        {"username": username.lower()},
        {"_id": 1},
    )

    if target and target["_id"] != user["_id"]:
        await db.follows.delete_one({
            "follower_id": user["_id"],
            "followee_id": target["_id"],
        })

        await mark_follow_request_unfollowed(
            db, user["_id"], target["_id"]
        )

        await cancel_follow_request(
            db, user["_id"], target["_id"]
        )

    return Response(status_code=204)
