from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.config.settings import Settings
from app.core.exceptions import BadRequestError


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """Reject oversized requests before JSON or multipart parsing allocates memory."""

    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self._maximum = settings.MAX_REQUEST_BODY_BYTES

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                if int(content_length) > self._maximum:
                    raise BadRequestError("Request body exceeds the configured size limit.", code="REQUEST_TOO_LARGE")
            except ValueError as exc:
                raise BadRequestError("Invalid Content-Length header.", code="INVALID_CONTENT_LENGTH") from exc
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Apply browser security headers without exposing infrastructure details."""

    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self._production = settings.is_production

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if self._production:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response
