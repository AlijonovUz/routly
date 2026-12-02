import json
import math
import time
import uuid

from typing import Any, Dict, Optional, Tuple
from routly.stores.base import (
    BaseRateLimitStore,
    BaseSessionStore,
    resolve_redis_client,
)


class RedisRateLimitStore(BaseRateLimitStore):
    """Redis Sorted Set sliding-window rate-limit store for multi-worker deployments."""

    def __init__(
        self,
        client: Optional[Any] = None,
        url: Optional[str] = None,
        prefix: str = "routly:ratelimit:",
    ) -> None:
        """Initializes the Redis rate-limit store with a client or connection URL."""
        self.client: Any = resolve_redis_client(client=client, url=url)
        self.prefix: str = prefix

    def check(
        self, key: str, max_requests: int, window: int
    ) -> Tuple[int, Optional[int]]:
        """Checks and records a hit using a Redis ZSET sliding window."""
        full_key = f"{self.prefix}{key}"
        now = time.time()
        cutoff = now - window

        pipe = self.client.pipeline()
        pipe.zremrangebyscore(full_key, "-inf", cutoff)
        pipe.zcard(full_key)
        _, current_count = pipe.execute()
        current_count = int(current_count)

        if current_count >= max_requests:
            oldest = self.client.zrange(full_key, 0, 0, withscores=True)
            if oldest:
                oldest_ts = float(oldest[0][1])
                retry_after = max(1, math.ceil(oldest_ts + window - now))
            else:
                retry_after = max(1, window)
            return 0, retry_after

        member = f"{now}:{uuid.uuid4().hex}"
        write_pipe = self.client.pipeline()
        write_pipe.zadd(full_key, {member: now})
        write_pipe.expire(full_key, window)
        write_pipe.execute()

        remaining = max(0, max_requests - (current_count + 1))
        return remaining, None

    def reset(self) -> None:
        """Deletes all rate-limit keys matching the configured prefix."""
        keys = list(self.client.keys(f"{self.prefix}*"))
        if keys:
            self.client.delete(*keys)


class RedisSessionStore(BaseSessionStore):
    """Redis-backed server-side session store supporting large payloads and TTL."""

    def __init__(
        self,
        client: Optional[Any] = None,
        url: Optional[str] = None,
        prefix: str = "routly:session:",
    ) -> None:
        """Initializes the Redis session store with a client or connection URL."""
        self.client: Any = resolve_redis_client(client=client, url=url)
        self.prefix: str = prefix

    def _key(self, session_id: str) -> str:
        """Builds the namespaced Redis key for a session ID."""
        return f"{self.prefix}{session_id}"

    def load(self, session_id: str) -> Dict[str, Any]:
        """Loads and JSON-decodes a session dictionary from Redis."""
        raw = self.client.get(self._key(session_id))
        if not raw:
            return {}

        text = raw.decode("UTF-8") if isinstance(raw, bytes) else str(raw)
        try:
            loaded = json.loads(text)
            return loaded if isinstance(loaded, dict) else {}
        except ValueError:
            return {}

    def save(self, session_id: str, data: Dict[str, Any], max_age: int) -> None:
        """Serializes and stores session data in Redis with a TTL in seconds."""
        payload = json.dumps(data)
        self.client.setex(self._key(session_id), max_age, payload)

    def delete(self, session_id: str) -> None:
        """Removes a stored session entry from Redis."""
        self.client.delete(self._key(session_id))
