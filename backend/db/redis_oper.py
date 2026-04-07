"""Redis 缓存操作"""
import json
from typing import Optional

import redis.asyncio as aioredis
from loguru import logger

from config.settings import settings

redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global redis_client
    if redis_client is None:
        redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return redis_client


async def cache_set(key: str, value: dict, expire: int = 3600):
    r = await get_redis()
    await r.set(key, json.dumps(value, ensure_ascii=False), ex=expire)
    logger.debug(f"缓存写入: {key}")


async def cache_get(key: str) -> Optional[dict]:
    r = await get_redis()
    data = await r.get(key)
    if data:
        logger.debug(f"缓存命中: {key}")
        return json.loads(data)
    return None


async def cache_delete(key: str):
    r = await get_redis()
    await r.delete(key)
