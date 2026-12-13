from typing import Literal

from pydantic import BaseModel


class DependencyHealth(BaseModel):
    status: Literal["healthy", "unhealthy", "unconfigured"]
    detail: str | None = None


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    environment: str
    dependencies: dict[str, DependencyHealth]
