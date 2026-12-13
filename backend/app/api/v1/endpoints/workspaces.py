import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.workspace_repository import (
    ActivityRepository,
    NotificationRepository,
    PreferenceRepository,
    WorkspaceRepository,
)
from app.schemas.auth import UserRole
from app.schemas.workspace import (
    WorkspaceCreateRequest,
    WorkspaceListResponse,
    WorkspaceOut,
    WorkspaceUpdateRequest,
)
from app.services.workspace_service import WorkspaceService

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


def get_workspace_service(db: Session = Depends(get_db_session)) -> WorkspaceService:
    return WorkspaceService(
        workspace_repo=WorkspaceRepository(db),
        activity_repo=ActivityRepository(db),
        preference_repo=PreferenceRepository(db),
        notification_repo=NotificationRepository(db),
    )


@router.get("", response_model=WorkspaceListResponse)
def list_workspaces(
    include_archived: bool = False,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceListResponse:
    result = service.list_workspaces(current_user, include_archived=include_archived)
    db.commit()
    return result


@router.post("", response_model=WorkspaceOut, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreateRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceOut:
    result = service.create_workspace(current_user, payload)
    db.commit()
    return result


@router.get("/{workspace_id}", response_model=WorkspaceOut)
def get_workspace(
    workspace_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceOut:
    return service.get_workspace(workspace_id, current_user)


@router.patch("/{workspace_id}", response_model=WorkspaceOut)
def update_workspace(
    workspace_id: uuid.UUID,
    payload: WorkspaceUpdateRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceOut:
    result = service.update_workspace(workspace_id, current_user, payload)
    db.commit()
    return result


@router.post("/{workspace_id}/activate", response_model=WorkspaceOut)
def activate_workspace(
    workspace_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceOut:
    result = service.activate_workspace(workspace_id, current_user)
    db.commit()
    return result


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def archive_workspace(
    workspace_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: WorkspaceService = Depends(get_workspace_service),
) -> None:
    service.archive_workspace(workspace_id, current_user)
    db.commit()
