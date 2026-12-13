from app.config.settings import Settings
from app.core.mysql import MySQLManager
from app.core.redis import RedisManager
from app.graph.client import Neo4jClient
from app.schemas.health import HealthResponse
from app.services.base import BaseService


class HealthService(BaseService):
    """Evaluates live connectivity across infrastructure dependencies."""

    def __init__(
        self,
        settings: Settings,
        mysql: MySQLManager,
        neo4j: Neo4jClient,
        redis: RedisManager,
    ) -> None:
        self._settings = settings
        self._mysql = mysql
        self._neo4j = neo4j
        self._redis = redis

    async def get_health(self) -> HealthResponse:
        mysql_health = await self._mysql.check_health()
        neo4j_health = await self._neo4j.check_health()
        redis_health = await self._redis.check_health()

        dependencies = {"mysql": mysql_health, "neo4j": neo4j_health, "redis": redis_health}
        if self._settings.is_production:
            dependencies = {
                name: health.model_copy(update={"detail": None})
                for name, health in dependencies.items()
            }

        all_healthy = all(dep.status == "healthy" for dep in dependencies.values())

        return HealthResponse(
            status="ok" if all_healthy else "degraded",
            service=self._settings.APP_NAME,
            version=self._settings.APP_VERSION,
            environment="production" if self._settings.is_production else self._settings.ENVIRONMENT,
            dependencies=dependencies,
        )
