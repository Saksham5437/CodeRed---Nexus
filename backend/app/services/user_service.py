import uuid

from app.auth.security import hash_token
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.repositories.workspace_repository import (
    ActivityRepository,
    PreferenceRepository,
    UserSessionReadRepository,
)
from app.schemas.auth import UserOut
from app.schemas.user import (
    UserPreferencesOut,
    UserPreferencesUpdateRequest,
    UserProfileUpdateRequest,
    UserSessionOut,
)
from app.services.base import BaseService


class UserService(BaseService):
    """Profile, application preferences, and active session management for authenticated users."""

    def __init__(
        self,
        preference_repo: PreferenceRepository,
        activity_repo: ActivityRepository,
        session_read_repo: UserSessionReadRepository,
    ) -> None:
        self._preference_repo = preference_repo
        self._activity_repo = activity_repo
        self._session_read_repo = session_read_repo

    def update_profile(
        self, current_user: User, payload: UserProfileUpdateRequest
    ) -> UserOut:
        current_user.full_name = payload.full_name
        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=None,
            activity_type="profile_updated",
            summary="Updated account profile name",
            target_path="/app/profile",
        )
        return UserOut.model_validate(current_user)

    def get_preferences(self, current_user: User) -> UserPreferencesOut:
        pref = self._preference_repo.get_or_create(current_user.id)
        return UserPreferencesOut.model_validate(pref)

    def update_preferences(
        self, current_user: User, payload: UserPreferencesUpdateRequest
    ) -> UserPreferencesOut:
        pref = self._preference_repo.get_or_create(current_user.id)
        if payload.notify_security_alerts is not None:
            pref.notify_security_alerts = payload.notify_security_alerts
        if payload.notify_workspace_events is not None:
            pref.notify_workspace_events = payload.notify_workspace_events
        if payload.compact_density is not None:
            pref.compact_density = payload.compact_density
        self._preference_repo.session.flush()
        self._preference_repo.session.refresh(pref)
        return UserPreferencesOut.model_validate(pref)

    def list_sessions(
        self, current_user: User, current_refresh_token: str | None
    ) -> list[UserSessionOut]:
        current_hash = hash_token(current_refresh_token) if current_refresh_token else None
        records = self._session_read_repo.list_for_user(current_user.id)
        return [
            UserSessionOut(
                id=record.id,
                created_at=record.created_at,
                expires_at=record.expires_at,
                revoked_at=record.revoked_at,
                is_current=(
                    current_hash is not None and record.refresh_token_hash == current_hash
                ),
            )
            for record in records
        ]

    def revoke_session(self, session_id: uuid.UUID, current_user: User) -> None:
        record = self._session_read_repo.get_by_id(session_id)
        if record is None:
            raise NotFoundError("Session not found.")
        if record.user_id != current_user.id:
            raise ForbiddenError("You cannot revoke another user's session.")
        if record.revoked_at is None:
            self._session_read_repo.revoke(record)
