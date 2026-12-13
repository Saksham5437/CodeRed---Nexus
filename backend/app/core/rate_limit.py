import asyncio
import time
from collections import defaultdict, deque

from app.core.exceptions import RateLimitError
from app.core.logging import get_logger
from app.core.redis import RedisManager

logger = get_logger(__name__)


class RateLimiter:
    """Fixed/sliding-window rate limiter backed by Redis with in-memory fallback."""

    def __init__(self, redis_manager: RedisManager | None = None) -> None:
        self._redis_manager = redis_manager
        self._memory_buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def enforce(self, key: str, max_requests: int, window_seconds: int) -> None:
        if max_requests <= 0:
            return

        if self._redis_manager is not None and self._redis_manager.is_configured:
            try:
                client = self._redis_manager.client
                redis_key = f"ratelimit:{key}"
                current = await client.incr(redis_key)
                if current == 1:
                    await client.expire(redis_key, window_seconds)
                if current > max_requests:
                    ttl = await client.ttl(redis_key)
                    raise RateLimitError(retry_after=max(1, int(ttl or window_seconds)))
                return
            except RateLimitError:
                raise
            except Exception as exc:
                logger.warning("Redis rate limiter fallback activated: %s", exc)

        await self._enforce_in_memory(key, max_requests, window_seconds)

    async def _enforce_in_memory(
        self, key: str, max_requests: int, window_seconds: int
    ) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds

        async with self._lock:
            bucket = self._memory_buckets[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= max_requests:
                retry_after = max(1, int(bucket[0] + window_seconds - now))
                raise RateLimitError(retry_after=retry_after)

            bucket.append(now)

    async def reset(self) -> None:
        async with self._lock:
            self._memory_buckets.clear()
