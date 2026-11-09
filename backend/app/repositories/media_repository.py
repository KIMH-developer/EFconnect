from datetime import datetime, timezone

from app.utils.mongo import oid


async def create_media(
    db,
    *,
    owner_id,
    object_key: str,
    original_filename: str,
    content_type: str,
    media_type: str,
    size_bytes: int,
    checksum: str | None = None,
) -> dict:
    """Save uploaded media metadata in MongoDB."""
    now = datetime.now(timezone.utc)

    document = {
        "owner_id": owner_id,
        "object_key": object_key,
        "original_filename": original_filename,
        "content_type": content_type,
        "media_type": media_type,
        "size_bytes": size_bytes,
        "checksum": checksum,
        "status": "ready",
        "created_at": now,
        "updated_at": now,
    }

    result = await db.media.insert_one(document)
    document["_id"] = result.inserted_id
    return document


async def get_media(db, media_id: str) -> dict | None:
    """Find a media record by its MongoDB ID."""
    return await db.media.find_one({"_id": oid(media_id)})


async def get_owned_media(db, media_id: str, owner_id) -> dict | None:
    """Find media only when it belongs to the requesting user."""
    return await db.media.find_one({
        "_id": oid(media_id),
        "owner_id": owner_id,
    })


async def list_owned_media(db, owner_id, limit: int = 50) -> list[dict]:
    """List a user's most recently uploaded media."""
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    cursor = (
        db.media.find({"owner_id": owner_id})
        .sort("created_at", -1)
        .limit(limit)
    )
    return await cursor.to_list(length=limit)


async def delete_owned_media(db, media_id: str, owner_id) -> bool:
    """Delete a media metadata record belonging to the requesting user."""
    result = await db.media.delete_one({
        "_id": oid(media_id),
        "owner_id": owner_id,
    })
    return result.deleted_count == 1