import json

from redis.asyncio import Redis

from app.config import settings


class WorkingMemory:
    """The 'Notepad' — sliding window of recent turns stored in Redis."""

    def __init__(self, redis: Redis):
        self.redis = redis
        self.max_turns = settings.WORKING_MEMORY_MAX_TURNS
        self.ttl = settings.WORKING_MEMORY_TTL

    def _key(self, session_id: str) -> str:
        return f"working_memory:{session_id}"

    async def get_history(self, session_id: str) -> list[dict]:
        raw = await self.redis.lrange(self._key(session_id), 0, -1)
        return [json.loads(item) for item in raw]

    async def append(self, session_id: str, role: str, content: str):
        entry = json.dumps({"role": role, "content": content})
        key = self._key(session_id)

        pipe = self.redis.pipeline()
        pipe.rpush(key, entry)
        # Keep last N exchanges (user + assistant = 2 entries per turn)
        pipe.ltrim(key, -(self.max_turns * 2), -1)
        pipe.expire(key, self.ttl)
        await pipe.execute()

    async def clear(self, session_id: str):
        await self.redis.delete(self._key(session_id))
