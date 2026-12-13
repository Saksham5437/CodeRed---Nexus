from fastapi import APIRouter, Depends

from app.dependencies.container import get_health_service
from app.schemas.health import HealthResponse
from app.services.health_service import HealthService

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="Service and dependency health status",
)
async def check_health(
    health_service: HealthService = Depends(get_health_service),
) -> HealthResponse:
    """Return service metadata and real-time MySQL, Neo4j, and Redis status."""
    return await health_service.get_health()
