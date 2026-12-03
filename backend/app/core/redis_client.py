"""Redis client configuration"""
import redis.asyncio as aioredis
from typing import Optional
import json
from datetime import timedelta

from app.core.config import settings


class RedisClient:
    """Async Redis client wrapper"""
    
    def __init__(self):
        self.client: Optional[aioredis.Redis] = None
    
    async def connect(self):
        """Connect to Redis"""
        self.client = await aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def close(self):
        """Close Redis connection"""
        if self.client:
            await self.client.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis"""
        if not self.client:
            return None
        return await self.client.get(key)
    
    async def set(
        self,
        key: str,
        value: str,
        expire: Optional[int] = None
    ):
        """Set value in Redis with optional expiration (seconds)"""
        if not self.client:
            return
        if expire:
            await self.client.setex(key, expire, value)
        else:
            await self.client.set(key, value)
    
    async def delete(self, key: str):
        """Delete key from Redis"""
        if not self.client:
            return
        await self.client.delete(key)
    
    async def get_json(self, key: str) -> Optional[dict]:
        """Get JSON value from Redis"""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(
        self,
        key: str,
        value: dict,
        expire: Optional[int] = None
    ):
        """Set JSON value in Redis"""
        await self.set(key, json.dumps(value), expire)
    
    async def increment(self, key: str) -> int:
        """Increment counter"""
        if not self.client:
            return 0
        return await self.client.incr(key)
    
    async def expire(self, key: str, seconds: int):
        """Set expiration on key"""
        if not self.client:
            return
        await self.client.expire(key, seconds)


# Global Redis client instance
redis_client = RedisClient()
