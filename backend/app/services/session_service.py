import uuid
from dataclasses import dataclass
from datetime import timedelta

from app.auth.security import ensure_utc, generate_opaque_token, hash_token
from app.config.settings import Settings
from app.core.exceptions import UnauthorizedError
from app.models.user import Session, utc_now
from app.repositories.user_repository import SessionRepository


@dataclass(frozen=True)
class IssuedSession:
    session: Session
    raw_refresh_token: str
    ttl_seconds: int


class SessionService:
    """Manages persistent rotating refresh-token sessions and revocation."""

    def __init__(self, session_repo: SessionRepository, settings: Settings) -> None:
        self._repo = session_repo
        self._settings = settings

    def create_session(
        self,
        user_id: uuid.UUID,
        *,
        remember_me: bool = False,
    ) -> IssuedSession:
        days = (
            self._settings.REFRESH_TOKEN_REMEMBER_DAYS
            if remember_me
            else self._settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        ttl = timedelta(days=days)
        raw_token = generate_opaque_token(48)
        token_hash = hash_token(raw_token)
        expires_at = utc_now() + ttl

        record = self._repo.create(
            user_id=user_id,
            refresh_token_hash=token_hash,
            expires_at=expires_at,
        )
        return IssuedSession(
            session=record,
            raw_refresh_token=raw_token,
            ttl_seconds=int(ttl.total_seconds()),
        )

    def rotate_session(self, raw_refresh_token: str) -> IssuedSession:
        now = utc_now()
        token_hash = hash_token(raw_refresh_token)
        existing = self._repo.get_by_token_hash(token_hash)

        if existing is None:
            raise UnauthorizedError("Invalid refresh session.")

        if existing.revoked_at is not None:
            self._repo.revoke_all_for_user(existing.user_id, now)
            raise UnauthorizedError("Refresh token has been revoked.")

        if ensure_utc(existing.expires_at) <= now:
            self._repo.revoke_session(existing, now)
            raise UnauthorizedError("Refresh session has expired.")

        self._repo.revoke_session(existing, now)
        remaining_ttl = ensure_utc(existing.expires_at) - now
        remember_me = remaining_ttl > timedelta(days=self._settings.REFRESH_TOKEN_EXPIRE_DAYS)
        return self.create_session(existing.user_id, remember_me=remember_me)

    def revoke_by_token(self, raw_refresh_token: str) -> None:
        token_hash = hash_token(raw_refresh_token)
        existing = self._repo.get_by_token_hash(token_hash)
        if existing is not None and existing.revoked_at is None:
            self._repo.revoke_session(existing, utc_now())

    def revoke_all_user_sessions(self, user_id: uuid.UUID) -> None:
        self._repo.revoke_all_for_user(user_id, utc_now())
