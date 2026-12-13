from neo4j import AsyncDriver, AsyncGraphDatabase

from app.config.settings import Settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger
from app.schemas.health import DependencyHealth

logger = get_logger(__name__)


class Neo4jClient:
    """Manages the Neo4j async Bolt driver for knowledge graph operations."""

    def __init__(self, settings: Settings) -> None:
        self._uri = settings.NEO4J_URI.strip()
        self._username = settings.NEO4J_USERNAME.strip()
        self._password = settings.NEO4J_PASSWORD
        self._driver: AsyncDriver | None = None

    @property
    def is_configured(self) -> bool:
        return bool(self._uri and self._username and self._password)

    def connect(self) -> None:
        if not self.is_configured:
            logger.warning("Neo4j credentials are not configured; Neo4j driver not initialized.")
            return

        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                self._uri,
                auth=(self._username, self._password),
            )
            logger.info("Neo4j async driver initialized.")

    async def disconnect(self) -> None:
        if self._driver is not None:
            await self._driver.close()
            self._driver = None
            logger.info("Neo4j async driver closed.")

    @property
    def driver(self) -> AsyncDriver:
        if self._driver is None:
            raise ConfigurationError("Neo4j driver is not configured or initialized.")
        return self._driver

    async def check_health(self) -> DependencyHealth:
        if not self.is_configured or self._driver is None:
            return DependencyHealth(status="unconfigured", detail="Neo4j credentials not set")
        try:
            await self._driver.verify_connectivity()
            return DependencyHealth(status="healthy")
        except Exception as exc:
            logger.warning("Neo4j health check failed: %s", exc)
            return DependencyHealth(status="unhealthy", detail=str(exc))
