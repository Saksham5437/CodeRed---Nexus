import uuid
from datetime import timedelta

from app.auth.security import ensure_utc, generate_opaque_token, hash_token
from app.config.settings import Settings
from app.core.exceptions import BadRequestError
from app.models.user import utc_now
from app.repositories.user_repository import (
    EmailVerificationRepository,
    PasswordResetRepository,
)


class TokenService:
    """Issues and validates single-use hashed tokens for email verification and password reset."""

    def __init__(
        self,
        verification_repo: EmailVerificationRepository,
        reset_repo: PasswordResetRepository,
        settings: Settings,
    ) -> None:
        self._verification_repo = verification_repo
        self._reset_repo = reset_repo
        self._settings = settings

    def create_email_verification_token(self, user_id: uuid.UUID) -> str:
        self._verification_repo.invalidate_pending_for_user(user_id)
        raw_token = generate_opaque_token(36)
        expires_at = utc_now() + timedelta(
            hours=self._settings.EMAIL_VERIFICATION_EXPIRE_HOURS
        )
        self._verification_repo.create(
            user_id=user_id,
            token_hash=hash_token(raw_token),
            expires_at=expires_at,
        )
        return raw_token

    def consume_email_verification_token(self, raw_token: str) -> uuid.UUID:
        now = utc_now()
        record = self._verification_repo.get_by_token_hash(hash_token(raw_token))
        if record is None or record.used_at is not None:
            raise BadRequestError(
                "Verification token is invalid or has already been used.",
                code="INVALID_VERIFICATION_TOKEN",
            )
        if ensure_utc(record.expires_at) <= now:
            raise BadRequestError(
                "Verification token has expired. Please request a new link.",
                code="EXPIRED_VERIFICATION_TOKEN",
            )
        self._verification_repo.mark_used(record, now)
        return record.user_id

    def create_password_reset_token(self, user_id: uuid.UUID) -> str:
        self._reset_repo.invalidate_pending_for_user(user_id)
        raw_token = generate_opaque_token(36)
        expires_at = utc_now() + timedelta(
            minutes=self._settings.PASSWORD_RESET_EXPIRE_MINUTES
        )
        self._reset_repo.create(
            user_id=user_id,
            token_hash=hash_token(raw_token),
            expires_at=expires_at,
        )
        return raw_token

    def consume_password_reset_token(self, raw_token: str) -> uuid.UUID:
        now = utc_now()
        record = self._reset_repo.get_by_token_hash(hash_token(raw_token))
        if record is None or record.used_at is not None:
            raise BadRequestError(
                "Password reset token is invalid or has already been used.",
                code="INVALID_RESET_TOKEN",
            )
        if ensure_utc(record.expires_at) <= now:
            raise BadRequestError(
                "Password reset token has expired. Please request a new link.",
                code="EXPIRED_RESET_TOKEN",
            )
        self._reset_repo.mark_used(record, now)
        return record.user_id
