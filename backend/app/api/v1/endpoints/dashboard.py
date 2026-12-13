import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.workspace_repository import (
    ActivityRepository,
    PreferenceRepository,
    WorkspaceRepository,
)
from app.schemas.auth import UserRole
from app.schemas.dashboard import ActivityListResponse, DashboardOverviewResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def get_dashboard_service(db: Session = Depends(get_db_session)) -> DashboardService:
    return DashboardService(
        workspace_repo=WorkspaceRepository(db),
        activity_repo=ActivityRepository(db),
        preference_repo=PreferenceRepository(db),
    )


@router.get("/overview", response_model=DashboardOverviewResponse)
def get_dashboard_overview(
    workspace_id: uuid.UUID | None = Query(default=None),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: DashboardService = Depends(get_dashboard_service),
) -> DashboardOverviewResponse:
    result = service.get_overview(current_user, workspace_id=workspace_id)
    db.commit()
    return result


@router.get("/activity", response_model=ActivityListResponse)
def get_dashboard_activity(
    workspace_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: DashboardService = Depends(get_dashboard_service),
) -> ActivityListResponse:
    return service.get_activity(current_user, workspace_id=workspace_id, limit=limit)
