# app/memory/redis_manager.py
import json
from collections.abc import Mapping

from redis.asyncio import Redis

from app.core.config import settings


class RedisManager:
    """Manage conversational history in Redis."""

    def __init__(
        self,
        key_prefix: str = "interviewflow",
        history_ttl: int = 86400,
    ) -> None:
        self.client: Redis = Redis.from_url(
            settings.redis_url,
            decode_responses=True,
        )
        self.key_prefix = key_prefix
        self.history_ttl = history_ttl

    def _get_history_key(self, conversation_id: str) -> str:
        """Build a namespaced Redis key for a conversation."""
        return (
            f"{self.key_prefix}:"
            f"conversation:{conversation_id}:messages"
        )

    async def connect(self) -> bool:
        """Check whether Redis is reachable."""
        return bool(await self.client.ping())

    async def append_message(
        self,
        conversation_id: str,
        message: Mapping[str, str],
    ) -> None:
        """Append one message to a conversation's history."""

        key = self._get_history_key(conversation_id)

        await self.client.rpush(
            key,
            json.dumps(dict(message), ensure_ascii=False),
        )

        # Refresh expiration whenever a new message is added.
        await self.client.expire(key, self.history_ttl)

    async def get_history(
        self,
        conversation_id: str,
    ) -> list[dict[str, str]]:
        """Retrieve all messages for a conversation."""

        key = self._get_history_key(conversation_id)

        messages = await self.client.lrange(key, 0, -1)

        return [
            json.loads(message)
            for message in messages
        ]

    async def clear_history(self, conversation_id: str) -> None:
        """Delete a conversation's history."""
        key = self._get_history_key(conversation_id)
        await self.client.delete(key)

    async def close(self) -> None:
        """Close the Redis connection."""
        await self.client.aclose()
