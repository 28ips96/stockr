import json
import redis.asyncio as aioredis
from app.core.config import settings

_redis = None


async def get_redis():
    global _redis
    if _redis is None:
        if settings.redis_url:
            _redis = aioredis.from_url(
                settings.redis_url,
                password=settings.redis_token,
                decode_responses=True,
            )
        else:
            # In-memory fallback for local dev without Redis
            _redis = FakeRedis()
    return _redis


async def cache_get(key: str):
    r = await get_redis()
    val = await r.get(key)
    return json.loads(val) if val else None


async def cache_set(key: str, value: dict, ttl: int = 900):
    r = await get_redis()
    await r.setex(key, ttl, json.dumps(value))


class FakeRedis:
    """Simple in-memory cache for local dev when Redis is not configured."""
    def __init__(self):
        self._store = {}

    async def get(self, key):
        return self._store.get(key)

    async def setex(self, key, ttl, value):
        self._store[key] = value
