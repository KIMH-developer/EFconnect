"""Persistence operations for private-account follow requests."""

from datetime import datetime, timezone

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError


async def create_follow_request(db, requester_id, target_id) -> dict:
    now = datetime.now(timezone.utc)
    document = {
        "requester_id": requester_id,
        "target_id": target_id,
        "status": "pending",
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = await db.follow_requests.insert_one(document)
        document["_id"] = result.inserted_id
        return document
    except DuplicateKeyError:
        existing = await db.follow_requests.find_one({
            "requester_id": requester_id,
            "target_id": target_id,
        })

        if existing and existing.get("status") == "pending":
            return existing

        if existing and existing.get("status") in {"rejected", "cancelled"}:
            retried = await db.follow_requests.find_one_and_update(
                {
                    "_id": existing["_id"],
                    "status": {"$in": ["rejected", "cancelled"]},
                },
                {
                    "$set": {
                        "status": "pending",
                        "created_at": now,
                        "updated_at": now,
                    }
                },
                return_document=ReturnDocument.AFTER,
            )
            if retried:
                return retried

            existing = await db.follow_requests.find_one({
                "requester_id": requester_id,
                "target_id": target_id,
            })
            if existing and existing.get("status") == "pending":
                return existing

        raise ValueError("A follow request already exists or was previously processed.")


async def get_pending_request(db, requester_id, target_id) -> dict | None:
    return await db.follow_requests.find_one({
        "requester_id": requester_id,
        "target_id": target_id,
        "status": "pending",
    })


async def list_incoming_requests(db, target_id, limit: int = 50) -> list[dict]:
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    cursor = (
        db.follow_requests.find({
            "target_id": target_id,
            "status": "pending",
        })
        .sort("created_at", -1)
        .limit(limit)
    )
    return await cursor.to_list(length=limit)


async def approve_follow_request(db, request_id, target_id) -> bool:
    now = datetime.now(timezone.utc)

    request = await db.follow_requests.find_one_and_update(
        {
            "_id": request_id,
            "target_id": target_id,
            "status": "pending",
        },
        {
            "$set": {
                "status": "approved",
                "updated_at": now,
            }
        },
        return_document=True,
    )

    if not request:
        return False

    try:
        await db.follows.update_one(
            {
                "follower_id": request["requester_id"],
                "followee_id": target_id,
            },
            {
                "$setOnInsert": {
                    "follower_id": request["requester_id"],
                    "followee_id": target_id,
                    "created_at": now,
                }
            },
            upsert=True,
        )
    except Exception:
        await db.follow_requests.update_one(
            {"_id": request_id, "status": "approved"},
            {"$set": {"status": "pending", "updated_at": now}},
        )
        raise

    return True


async def reject_follow_request(db, request_id, target_id) -> bool:
    result = await db.follow_requests.update_one(
        {
            "_id": request_id,
            "target_id": target_id,
            "status": "pending",
        },
        {
            "$set": {
                "status": "rejected",
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    return result.modified_count == 1


async def cancel_follow_request(db, requester_id, target_id) -> bool:
    result = await db.follow_requests.delete_one({
        "requester_id": requester_id,
        "target_id": target_id,
        "status": "pending",
    })
    return result.deleted_count == 1

async def mark_follow_request_unfollowed(db, requester_id, target_id) -> bool:
    """Mark an approved private-account follow request as ended by unfollowing."""
    result = await db.follow_requests.update_one(
        {
            "requester_id": requester_id,
            "target_id": target_id,
            "status": "approved",
        },
        {
            "$set": {
                "status": "cancelled",
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    return result.modified_count == 1

