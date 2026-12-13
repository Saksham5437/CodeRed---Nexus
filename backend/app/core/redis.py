import redis.asyncio as aioredis

from app.config.settings import Settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger
from app.schemas.health import DependencyHealth

logger = get_logger(__name__)


class RedisManager:
    """Manages the async Redis client for caching and task coordination."""

    def __init__(self, settings: Settings) -> None:
        self._url = settings.REDIS_URL.strip()
        self._client: aioredis.Redis | None = None

    @property
    def is_configured(self) -> bool:
        return bool(self._url)

    def connect(self) -> None:
        if not self.is_configured:
            logger.warning("REDIS_URL is not configured; Redis client not initialized.")
            return

        if self._client is None:
            self._client = aioredis.from_url(self._url, decode_responses=True)
            logger.info("Redis async client initialized.")

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
            logger.info("Redis async client closed.")

    @property
    def client(self) -> aioredis.Redis:
        if self._client is None:
            raise ConfigurationError("Redis client is not configured or initialized.")
        return self._client

    async def check_health(self) -> DependencyHealth:
        if not self.is_configured or self._client is None:
            return DependencyHealth(status="unconfigured", detail="REDIS_URL not set")
        try:
            await self._client.ping()
            return DependencyHealth(status="healthy")
        except Exception as exc:
            logger.warning("Redis health check failed: %s", exc)
            return DependencyHealth(status="unhealthy", detail=str(exc))
