from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import get_settings

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect() -> None:
    global _client, _db
    s = get_settings()
    _client = AsyncIOMotorClient(s.mongo_uri)
    _db = _client[s.mongo_db]
    await ensure_indexes(_db)


async def close() -> None:
    if _client:
        _client.close()


def get_db() -> AsyncIOMotorDatabase:
    return _db


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    await db.posts.create_index([("author_id", 1), ("_id", -1)])
    await db.follows.create_index([("follower_id", 1), ("followee_id", 1)], unique=True)
    await db.follow_requests.create_index(
        [("requester_id", 1), ("target_id", 1)], unique=True
    )
    await db.follow_requests.create_index(
        [("target_id", 1), ("status", 1), ("created_at", -1)]
    )
    await db.likes.create_index([("user_id", 1), ("post_id", 1)], unique=True)
    await db.comments.create_index([("post_id", 1), ("_id", 1)])
    await db.messages.create_index([("sender_id", 1), ("recipient_id", 1), ("created_at", -1)])
    await db.stories.create_index("expires_at", expireAfterSeconds=0)
    await db.stories.create_index([("author_id", 1), ("created_at", -1)])
    await db.notifications.create_index([("user_id", 1), ("created_at", -1)])
    await db.email_codes.create_index(
        [("email", 1), ("purpose", 1)], unique=True
    )
    await db.email_codes.create_index("expires_at", expireAfterSeconds=0)
    await db.media.create_index([("owner_id", 1), ("created_at", -1)])
