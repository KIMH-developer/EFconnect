import redis.asyncio as redis

from app.core.config import get_settings

_r: redis.Redis | None = None


async def connect() -> None:
    global _r
    _r = redis.from_url(get_settings().redis_url, decode_responses=True)


async def close() -> None:
    if _r:
        await _r.aclose()


def get_cache() -> redis.Redis:
    return _r
