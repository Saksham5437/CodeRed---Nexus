import uuid

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.permissions import Permission, has_permission
from app.auth.security import constant_time_compare, decode_access_token
from app.config.settings import Settings, get_settings
from app.core.exceptions import EmailNotVerifiedError, ForbiddenError, UnauthorizedError
from app.core.rate_limit import RateLimiter
from app.dependencies.container import get_db_session
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPayload, UserRole

bearer_scheme = HTTPBearer(auto_error=False)


def get_rate_limiter(request: Request) -> RateLimiter:
    return request.app.state.rate_limiter


def get_client_ip(request: Request, settings: Settings | None = None) -> str:
    if settings is not None and settings.TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(scope: str, max_requests_attr: str):
    """Dependency factory enforcing per-IP rate limiting for sensitive auth actions."""

    async def limiter_dependency(
        request: Request,
        settings: Settings = Depends(get_settings),
        limiter: RateLimiter = Depends(get_rate_limiter),
    ) -> None:
        max_requests = getattr(settings, max_requests_attr)
        client_ip = get_client_ip(request, settings)
        await limiter.enforce(
            key=f"{scope}:{client_ip}",
            max_requests=max_requests,
            window_seconds=settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )

    return limiter_dependency


def get_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> TokenPayload:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Authentication required.")
    decoded = decode_access_token(credentials.credentials, settings)
    try:
        return TokenPayload(sub=str(decoded["sub"]), role=UserRole(decoded["role"]))
    except (KeyError, ValueError) as exc:
        raise UnauthorizedError("Invalid authentication token claims.") from exc


def get_current_user(
    token_payload: TokenPayload = Depends(get_token_payload),
    db: Session = Depends(get_db_session),
) -> User:
    try:
        user_id = uuid.UUID(token_payload.sub)
    except ValueError as exc:
        raise UnauthorizedError("Invalid authentication subject.") from exc

    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Account is unavailable or deactivated.")
    if not user.is_verified:
        raise EmailNotVerifiedError()
    return user


def require_roles(*allowed_roles: UserRole):
    """Enforce server-side role membership from the persisted User record."""

    def role_dependency(current_user: User = Depends(get_current_user)) -> User:
        try:
            user_role = UserRole(current_user.role)
        except ValueError as exc:
            raise ForbiddenError("Invalid account role.") from exc
        if user_role not in allowed_roles:
            raise ForbiddenError("Insufficient permissions to access this resource.")
        return current_user

    return role_dependency


def require_permission(permission: Permission):
    """Enforce fine-grained server-side permission check."""

    def permission_dependency(current_user: User = Depends(get_current_user)) -> User:
        user_role = UserRole(current_user.role)
        if not has_permission(user_role, permission):
            raise ForbiddenError("Insufficient permissions for this operation.")
        return current_user

    return permission_dependency


def require_csrf(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    """Validate double-submit CSRF cookie vs header when cookie-based refresh auth is used."""
    refresh_cookie = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    if not refresh_cookie:
        return

    csrf_cookie = request.cookies.get(settings.CSRF_COOKIE_NAME)
    csrf_header = request.headers.get(settings.CSRF_HEADER_NAME)
    if not csrf_cookie or not csrf_header or not constant_time_compare(csrf_cookie, csrf_header):
        raise ForbiddenError("Invalid or missing CSRF verification token.")
