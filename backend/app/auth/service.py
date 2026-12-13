from dataclasses import dataclass

from fastapi import status
from app.auth.security import create_access_token, hash_password, verify_password
from app.auth.token_service import TokenService
from app.config.settings import Settings
from app.core.exceptions import (
    ConflictError,
    EmailDeliveryError,
    EmailNotVerifiedError,
    UnauthorizedError,
)
from app.models.user import User, utc_now
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    AuthSessionResponse,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    RegisterResponse,
    ResendVerificationRequest,
    ResetPasswordRequest,
    UserOut,
    UserRole,
    VerifyEmailRequest,
)
from app.services.email_service import EmailService
from app.services.session_service import SessionService


@dataclass(frozen=True)
class AuthCookieIssueResult:
    response: AuthSessionResponse
    raw_refresh_token: str
    refresh_ttl_seconds: int


class AuthService:
    """Domain orchestration for registration, login, session rotation, verification, and recovery."""

    def __init__(
        self,
        *,
        settings: Settings,
        user_repo: UserRepository,
        session_service: SessionService,
        token_service: TokenService,
        email_service: EmailService,
    ) -> None:
        self._settings = settings
        self._user_repo = user_repo
        self._session_service = session_service
        self._token_service = token_service
        self._email_service = email_service

    def register(self, payload: RegisterRequest) -> RegisterResponse:
        existing = self._user_repo.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError("An account with this email address already exists.")

        user = self._user_repo.create(
            full_name=payload.full_name,
            email=payload.email,
            password_hash=hash_password(payload.password),
            role=UserRole.USER.value,
            is_verified=False,
        )

        verification_token = self._token_service.create_email_verification_token(user.id)
        delivery = self._email_service.send_verification_email(
            to_email=user.email,
            full_name=user.full_name,
            verification_token=verification_token,
        )

        message = (
            "Account created. Please check your email to verify your address before signing in."
            if delivery.sent
            else "Account created, but automated email delivery is not configured on this server."
        )

        return RegisterResponse(
            message=message,
            email=user.email,
            verification_required=True,
            email_dispatched=delivery.sent,
        )

    def login(self, payload: LoginRequest) -> AuthCookieIssueResult:
        user = self._user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Invalid email or password.")

        if not user.is_active:
            raise UnauthorizedError("Invalid email or password.")

        if not user.is_verified:
            raise EmailNotVerifiedError()

        self._user_repo.update_last_login(user, utc_now())
        issued = self._session_service.create_session(
            user.id,
            remember_me=payload.remember_me,
        )

        access_token = create_access_token(
            subject=str(user.id),
            role=user.role,
            settings=self._settings,
        )

        return AuthCookieIssueResult(
            response=AuthSessionResponse(
                access_token=access_token,
                expires_in=self._settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                user=UserOut.model_validate(user),
            ),
            raw_refresh_token=issued.raw_refresh_token,
            refresh_ttl_seconds=issued.ttl_seconds,
        )

    def refresh(self, raw_refresh_token: str | None) -> AuthCookieIssueResult:
        if not raw_refresh_token:
            raise UnauthorizedError("Missing refresh session.")

        issued = self._session_service.rotate_session(raw_refresh_token)
        user = self._user_repo.get_by_id(issued.session.user_id)
        if user is None or not user.is_active or not user.is_verified:
            self._session_service.revoke_all_user_sessions(issued.session.user_id)
            raise UnauthorizedError("Session is no longer valid.")

        access_token = create_access_token(
            subject=str(user.id),
            role=user.role,
            settings=self._settings,
        )

        return AuthCookieIssueResult(
            response=AuthSessionResponse(
                access_token=access_token,
                expires_in=self._settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                user=UserOut.model_validate(user),
            ),
            raw_refresh_token=issued.raw_refresh_token,
            refresh_ttl_seconds=issued.ttl_seconds,
        )

    def logout(self, raw_refresh_token: str | None) -> MessageResponse:
        if raw_refresh_token:
            self._session_service.revoke_by_token(raw_refresh_token)
        return MessageResponse(message="Signed out successfully.")

    def verify_email(self, payload: VerifyEmailRequest) -> MessageResponse:
        user_id = self._token_service.consume_email_verification_token(payload.token)
        user = self._user_repo.get_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("Account is unavailable.")
        if not user.is_verified:
            self._user_repo.mark_verified(user)
        return MessageResponse(message="Email verified successfully. You may now sign in.")

    def resend_verification(
        self, payload: ResendVerificationRequest
    ) -> MessageResponse:
        if not self._email_service.is_configured:
            raise EmailDeliveryError(
                "Email provider is not configured. Configure SMTP settings in backend/.env.",
                code="EMAIL_PROVIDER_NOT_CONFIGURED",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        user = self._user_repo.get_by_email(payload.email)
        dispatched: bool | None = None

        if user is not None and user.is_active and not user.is_verified:
            token = self._token_service.create_email_verification_token(user.id)
            delivery = self._email_service.send_verification_email(
                to_email=user.email,
                full_name=user.full_name,
                verification_token=token,
            )
            if not delivery.sent:
                raise EmailDeliveryError(
                    delivery.detail or "Email provider did not accept the verification email.",
                    code="EMAIL_PROVIDER_NOT_CONFIGURED",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            dispatched = delivery.sent

        return MessageResponse(
            message="If your account requires verification, a new verification email has been sent.",
            email_dispatched=dispatched,
        )

    def forgot_password(self, payload: ForgotPasswordRequest) -> MessageResponse:
        user = self._user_repo.get_by_email(payload.email)
        dispatched: bool | None = None

        if user is not None and user.is_active:
            token = self._token_service.create_password_reset_token(user.id)
            delivery = self._email_service.send_password_reset_email(
                to_email=user.email,
                full_name=user.full_name,
                reset_token=token,
            )
            dispatched = delivery.sent

        return MessageResponse(
            message="If an account matches that email address, password reset instructions have been processed.",
            email_dispatched=dispatched,
        )

    def reset_password(self, payload: ResetPasswordRequest) -> MessageResponse:
        user_id = self._token_service.consume_password_reset_token(payload.token)
        user = self._user_repo.get_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("Account is unavailable.")

        self._user_repo.update_password(user, hash_password(payload.new_password))
        self._session_service.revoke_all_user_sessions(user.id)
        return MessageResponse(
            message="Password updated successfully. Please sign in with your new password."
        )
