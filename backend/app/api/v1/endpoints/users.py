import uuid

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.workspace_repository import (
    ActivityRepository,
    PreferenceRepository,
    UserSessionReadRepository,
)
from app.schemas.auth import UserOut, UserRole
from app.schemas.user import (
    UserPreferencesOut,
    UserPreferencesUpdateRequest,
    UserProfileUpdateRequest,
    UserSessionOut,
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


def get_user_service(db: Session = Depends(get_db_session)) -> UserService:
    return UserService(
        preference_repo=PreferenceRepository(db),
        activity_repo=ActivityRepository(db),
        session_read_repo=UserSessionReadRepository(db),
    )


@router.get("/me", response_model=UserOut)
def get_user_profile(
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
) -> UserOut:
    return UserOut.model_validate(current_user)


@router.patch("/me", response_model=UserOut)
def update_user_profile(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: UserService = Depends(get_user_service),
) -> UserOut:
    result = service.update_profile(current_user, payload)
    db.commit()
    return result


@router.get("/me/preferences", response_model=UserPreferencesOut)
def get_user_preferences(
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: UserService = Depends(get_user_service),
) -> UserPreferencesOut:
    result = service.get_preferences(current_user)
    db.commit()
    return result


@router.patch("/me/preferences", response_model=UserPreferencesOut)
def update_user_preferences(
    payload: UserPreferencesUpdateRequest,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: UserService = Depends(get_user_service),
) -> UserPreferencesOut:
    result = service.update_preferences(current_user, payload)
    db.commit()
    return result


@router.get("/me/sessions", response_model=list[UserSessionOut])
def list_user_sessions(
    request: Request,
    settings: Settings = Depends(get_settings),
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    service: UserService = Depends(get_user_service),
) -> list[UserSessionOut]:
    refresh_cookie = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    return service.list_sessions(current_user, refresh_cookie)


@router.delete("/me/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_user_session(
    session_id: uuid.UUID,
    current_user: User = Depends(require_roles(UserRole.USER, UserRole.ADMIN)),
    db: Session = Depends(get_db_session),
    service: UserService = Depends(get_user_service),
) -> None:
    service.revoke_session(session_id, current_user)
    db.commit()
