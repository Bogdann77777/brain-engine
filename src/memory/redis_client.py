import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool

class RedisClient:
    def __init__(self, url: str = "redis://localhost:6379/0"):
        self.pool = ConnectionPool.from_url(url)
        self.redis = redis.Redis(connection_pool=self.pool)

    async def get(self, key: str) -> str:
        return await self.redis.get(key)

    async def set(self, key: str, value: str, expire: int = None) -> bool:
        return await self.redis.set(key, value, ex=expire)

    async def delete(self, key: str) -> bool:
        return await self.redis.delete(key) > 0

    async def expire(self, key: str, seconds: int) -> bool:
        return await self.redis.expire(key, seconds)

    async def close(self):
        await self.redis.close()
        await self.pool.disconnect()