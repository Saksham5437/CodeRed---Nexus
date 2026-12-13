from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import (
    get_current_user,
    rate_limit,
    require_csrf,
)
from app.auth.security import generate_opaque_token
from app.auth.service import AuthService
from app.auth.token_service import TokenService
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.user_repository import (
    EmailVerificationRepository,
    PasswordResetRepository,
    SessionRepository,
    UserRepository,
)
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
    VerifyEmailRequest,
)
from app.services.email_service import EmailProvider, EmailService
from app.services.session_service import SessionService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_email_provider(request: Request) -> EmailProvider | None:
    return getattr(request.app.state, "email_provider", None)


def get_auth_service(
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    email_provider: EmailProvider | None = Depends(get_email_provider),
) -> AuthService:
    return AuthService(
        settings=settings,
        user_repo=UserRepository(db),
        session_service=SessionService(SessionRepository(db), settings),
        token_service=TokenService(
            EmailVerificationRepository(db),
            PasswordResetRepository(db),
            settings,
        ),
        email_service=EmailService(settings, provider=email_provider),
    )


def _set_auth_cookies(
    response: Response,
    *,
    refresh_token: str,
    max_age_seconds: int,
    settings: Settings,
) -> None:
    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=max_age_seconds,
        httponly=True,
        secure=settings.secure_cookies,
        samesite=settings.COOKIE_SAMESITE,
        path=f"{settings.API_V1_PREFIX}/auth",
    )
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=generate_opaque_token(24),
        max_age=max_age_seconds,
        httponly=False,
        secure=settings.secure_cookies,
        samesite=settings.COOKIE_SAMESITE,
        path="/",
    )


def _clear_auth_cookies(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        path=f"{settings.API_V1_PREFIX}/auth",
        samesite=settings.COOKIE_SAMESITE,
    )
    response.delete_cookie(
        key=settings.CSRF_COOKIE_NAME,
        path="/",
        samesite=settings.COOKIE_SAMESITE,
    )


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("register", "AUTH_REGISTER_RATE_LIMIT"))],
    summary="Register a new standard user account",
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db_session),
    service: AuthService = Depends(get_auth_service),
) -> RegisterResponse:
    result = service.register(payload)
    db.commit()
    return result


@router.post(
    "/login",
    response_model=AuthSessionResponse,
    dependencies=[Depends(rate_limit("login", "AUTH_LOGIN_RATE_LIMIT"))],
    summary="Authenticate user and establish session",
)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    service: AuthService = Depends(get_auth_service),
) -> AuthSessionResponse:
    issued = service.login(payload)
    db.commit()
    _set_auth_cookies(
        response,
        refresh_token=issued.raw_refresh_token,
        max_age_seconds=issued.refresh_ttl_seconds,
        settings=settings,
    )
    return issued.response


@router.post(
    "/refresh",
    response_model=AuthSessionResponse,
    dependencies=[Depends(require_csrf)],
    summary="Rotate refresh session and issue a fresh access token",
)
def refresh_session(
    request: Request,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    service: AuthService = Depends(get_auth_service),
) -> AuthSessionResponse:
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    try:
        issued = service.refresh(raw_refresh)
        db.commit()
    except Exception:
        db.commit()
        _clear_auth_cookies(response, settings)
        raise

    _set_auth_cookies(
        response,
        refresh_token=issued.raw_refresh_token,
        max_age_seconds=issued.refresh_ttl_seconds,
        settings=settings,
    )
    return issued.response


@router.post(
    "/logout",
    response_model=MessageResponse,
    dependencies=[Depends(require_csrf)],
    summary="Revoke active refresh session and clear auth cookies",
)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    raw_refresh = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    result = service.logout(raw_refresh)
    db.commit()
    _clear_auth_cookies(response, settings)
    return result


@router.get(
    "/me",
    response_model=UserOut,
    summary="Retrieve authenticated current user profile",
)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit("recovery", "AUTH_RECOVERY_RATE_LIMIT"))],
    summary="Initiate password reset workflow",
)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db_session),
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    result = service.forgot_password(payload)
    db.commit()
    return result


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Complete password reset with single-use token",
)
def reset_password(
    payload: ResetPasswordRequest,
    response: Response,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    result = service.reset_password(payload)
    db.commit()
    _clear_auth_cookies(response, settings)
    return result


@router.post(
    "/verify-email",
    response_model=MessageResponse,
    summary="Verify email address using single-use token",
)
def verify_email(
    payload: VerifyEmailRequest,
    db: Session = Depends(get_db_session),
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    result = service.verify_email(payload)
    db.commit()
    return result


@router.post(
    "/resend-verification",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit("resend_verification", "AUTH_RECOVERY_RATE_LIMIT"))],
    summary="Resend verification email for unverified accounts",
)
def resend_verification(
    payload: ResendVerificationRequest,
    db: Session = Depends(get_db_session),
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    result = service.resend_verification(payload)
    db.commit()
    return result
