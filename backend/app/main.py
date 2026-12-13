from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.config.settings import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.mysql import MySQLManager
from app.core.rate_limit import RateLimiter
from app.core.redis import RedisManager
from app.graph.client import Neo4jClient
from app.middleware.request_logging import RequestLoggingMiddleware
from app.middleware.security import RequestSizeLimitMiddleware, SecurityHeadersMiddleware
from app.services.email_service import build_email_provider


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize and cleanly tear down infrastructure clients."""
    settings: Settings = app.state.settings
    logger = get_logger(__name__)
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)

    app.state.mysql.connect()
    app.state.neo4j.connect()
    app.state.redis.connect()
    try:
        app.state.email_provider = build_email_provider(settings)
        logger.info("Email provider initialized: %s", settings.EMAIL_PROVIDER)
    except Exception as exc:
        app.state.email_provider = None
        logger.error("Email provider configuration error at startup: %s", exc)

    try:
        yield
    finally:
        app.state.mysql.disconnect()
        await app.state.neo4j.disconnect()
        await app.state.redis.disconnect()
        logger.info("Shutdown complete for %s", settings.APP_NAME)


def create_application(settings: Settings | None = None) -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.LOG_LEVEL)

    app = FastAPI(
        title=resolved_settings.APP_NAME,
        version=resolved_settings.APP_VERSION,
        description="Intelligent Knowledge Graph Visualization — Unisys PS-01 API",
        docs_url="/docs" if resolved_settings.docs_enabled else None,
        redoc_url="/redoc" if resolved_settings.docs_enabled else None,
        openapi_url=f"{resolved_settings.API_V1_PREFIX}/openapi.json" if resolved_settings.docs_enabled else None,
        lifespan=lifespan,
    )

    app.state.settings = resolved_settings
    # Ensure every dependency factory observes the settings object used to build this app,
    # which is critical for isolated tests and for multi-environment deployments.
    app.dependency_overrides[get_settings] = lambda: resolved_settings
    app.state.mysql = MySQLManager(resolved_settings)
    app.state.neo4j = Neo4jClient(resolved_settings)
    app.state.redis = RedisManager(resolved_settings)
    app.state.rate_limiter = RateLimiter(app.state.redis)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins,
        allow_credentials=True,
        allow_methods=resolved_settings.cors_methods,
        allow_headers=resolved_settings.cors_headers,
    )
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(RequestSizeLimitMiddleware, settings=resolved_settings)
    app.add_middleware(SecurityHeadersMiddleware, settings=resolved_settings)

    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix=resolved_settings.API_V1_PREFIX)

    return app


app = create_application()
