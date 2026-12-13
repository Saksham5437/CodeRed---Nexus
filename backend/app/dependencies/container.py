from collections.abc import Generator

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import decode_access_token
from app.config.settings import Settings, get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.mysql import MySQLManager
from app.core.redis import RedisManager
from app.graph.client import Neo4jClient
from app.schemas.auth import TokenPayload, UserRole
from app.services.health_service import HealthService

bearer_scheme = HTTPBearer(auto_error=False)


def get_mysql_manager(request: Request) -> MySQLManager:
    return request.app.state.mysql


def get_neo4j_client(request: Request) -> Neo4jClient:
    return request.app.state.neo4j


def get_redis_manager(request: Request) -> RedisManager:
    return request.app.state.redis


def get_db_session(
    mysql: MySQLManager = Depends(get_mysql_manager),
) -> Generator[Session, None, None]:
    yield from mysql.get_session()


def get_health_service(
    settings: Settings = Depends(get_settings),
    mysql: MySQLManager = Depends(get_mysql_manager),
    neo4j: Neo4jClient = Depends(get_neo4j_client),
    redis: RedisManager = Depends(get_redis_manager),
) -> HealthService:
    return HealthService(
        settings=settings,
        mysql=mysql,
        neo4j=neo4j,
        redis=redis,
    )


def get_current_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> TokenPayload:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Missing bearer token.")
    decoded = decode_access_token(credentials.credentials, settings)
    try:
        return TokenPayload(sub=str(decoded["sub"]), role=UserRole(decoded["role"]))
    except (KeyError, ValueError) as exc:
        raise UnauthorizedError("Malformed authentication token claims.") from exc


def require_roles(*allowed_roles: UserRole):
    """Dependency factory enforcing role-based access control on endpoints."""

    def role_checker(
        token_payload: TokenPayload = Depends(get_current_token_payload),
    ) -> TokenPayload:
        if token_payload.role not in allowed_roles:
            raise ForbiddenError("You do not have permission to access this resource.")
        return token_payload

    return role_checker
