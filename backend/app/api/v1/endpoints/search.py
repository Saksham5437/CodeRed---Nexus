import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository
from app.schemas.auth import UserRole
from app.schemas.search import GlobalSearchResponse, SearchScope
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search"])


def get_search_service(db: Session = Depends(get_db_session)) -> SearchService:
    return SearchService(
        workspace_repo=WorkspaceRepository(db),
        activity_repo=ActivityRepository(db),
    )


@router.get("", response_model=GlobalSearchResponse)
def global_search(
    q: str = Query(default="", max_length=200),
    scope: SearchScope = Query(default="all"),
    workspace_id: uuid.UUID | None = Query(default=None),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: SearchService = Depends(get_search_service),
) -> GlobalSearchResponse:
    result = service.search(
        current_user=current_user,
        query=q,
        scope=scope,
        workspace_id=workspace_id,
    )
    db.commit()
    return result
