from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from neo4j import AsyncSession

from app.config.settings import Settings
from app.core.exceptions import AppError
from app.graph.client import Neo4jClient

T = TypeVar("T")


class GraphDatabaseError(AppError):
    """Raised when Neo4j query execution fails."""

    def __init__(self, message: str = "Neo4j query execution failed.") -> None:
        super().__init__(message=message, code="GRAPH_QUERY_ERROR", status_code=502)


class Neo4jConnectionManager:
    """Thin query execution facade reusing the shared Neo4jClient driver."""

    def __init__(self, client: Neo4jClient, settings: Settings) -> None:
        self._client = client
        self._timeout = settings.NEO4J_QUERY_TIMEOUT_SECONDS

    @property
    def is_configured(self) -> bool:
        return self._client.is_configured

    async def execute_read(
        self, work: Callable[[AsyncSession], Awaitable[T]]
    ) -> T:
        driver = self._client.driver
        async with driver.session() as session:
            return await work(session)

    async def execute_write(
        self, work: Callable[[AsyncSession], Awaitable[T]]
    ) -> T:
        driver = self._client.driver
        async with driver.session() as session:
            return await work(session)

    @property
    def query_timeout(self) -> float:
        return self._timeout


__all__ = ["Neo4jClient", "Neo4jConnectionManager", "GraphDatabaseError"]
