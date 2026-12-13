from collections.abc import Generator
from contextlib import contextmanager

import anyio
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import InterfaceError, OperationalError, ProgrammingError
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import Settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger
from app.schemas.health import DependencyHealth

logger = get_logger(__name__)


class MySQLManager:
    """Centralized MySQL 8.x SQLAlchemy engine, pooling, session, and transaction manager."""

    def __init__(self, settings: Settings) -> None:
        self._url = settings.mysql_url
        self._missing_fields = settings.missing_mysql_fields
        self._password = settings.MYSQL_PASSWORD
        self._host = settings.MYSQL_HOST.strip()
        self._port = settings.MYSQL_PORT
        self._database = settings.MYSQL_DATABASE.strip()
        self._user = settings.MYSQL_USER.strip()
        self._engine: Engine | None = None
        self._session_factory: sessionmaker[Session] | None = None
        self._startup_error: str | None = None

    @property
    def is_configured(self) -> bool:
        return self._url is not None

    @property
    def startup_error(self) -> str | None:
        return self._startup_error

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            raise ConfigurationError(
                self._startup_error or "MySQL connection is not configured or initialized."
            )
        return self._engine

    def _sanitize_error(self, exc: Exception) -> str:
        raw = str(getattr(exc, "orig", exc) or exc)
        if self._password:
            raw = raw.replace(self._password, "***")
        return raw

    def connect(self) -> None:
        if self._url is None:
            missing_list = ", ".join(self._missing_fields) if self._missing_fields else "MYSQL_HOST, MYSQL_USER, MYSQL_DATABASE"
            self._startup_error = (
                f"MySQL environment variables are not configured ({missing_list}). "
                "Create backend/.env or export MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, and MYSQL_DATABASE."
            )
            logger.warning(self._startup_error)
            return

        if self._engine is None:
            self._engine = create_engine(
                self._url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                pool_recycle=1800,
                future=True,
            )
            self._session_factory = sessionmaker(
                bind=self._engine,
                class_=Session,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )

        try:
            self._ping_sync()
            self._startup_error = None
            logger.info(
                "MySQL connection verified (driver=pymysql, host=%s, port=%s, user=%s, database=%s, pool_size=10).",
                self._host,
                self._port,
                self._user,
                self._database,
            )
        except Exception as exc:
            detail = self._sanitize_error(exc)
            self._startup_error = (
                f"MySQL startup connection failed ({self._host}:{self._port}/{self._database}): {detail}"
            )
            logger.error(self._startup_error, exc_info=True)

    def disconnect(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("MySQL SQLAlchemy engine disposed.")

    def _translate_db_error(self, exc: Exception) -> ConfigurationError:
        detail = self._sanitize_error(exc)
        if isinstance(exc, ProgrammingError):
            message = (
                f"MySQL schema error on '{self._database}' (ensure Alembic migrations have been executed): {detail}"
            )
        else:
            message = f"MySQL connection error on '{self._host}:{self._port}/{self._database}': {detail}"
        self._startup_error = message
        logger.error(message, exc_info=True)
        return ConfigurationError(message)

    def get_session(self) -> Generator[Session, None, None]:
        """Yield a managed transactional session and expose real MySQL errors clearly."""
        if self._session_factory is None:
            raise ConfigurationError(
                self._startup_error or "MySQL connection is not configured or initialized."
            )
        session = self._session_factory()
        try:
            yield session
        except (OperationalError, InterfaceError, ProgrammingError) as exc:
            session.rollback()
            raise self._translate_db_error(exc) from exc
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        """Context manager for explicit background/CLI transactional work."""
        if self._session_factory is None:
            raise ConfigurationError(
                self._startup_error or "MySQL connection is not configured or initialized."
            )
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except (OperationalError, InterfaceError, ProgrammingError) as exc:
            session.rollback()
            raise self._translate_db_error(exc) from exc
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def _ping_sync(self) -> None:
        assert self._engine is not None
        with self._engine.connect() as conn:
            conn.execute(text("SELECT 1"))

    async def check_health(self) -> DependencyHealth:
        if not self.is_configured or self._engine is None:
            missing_list = ", ".join(self._missing_fields) if self._missing_fields else "MYSQL_HOST, MYSQL_USER, MYSQL_DATABASE"
            return DependencyHealth(
                status="unconfigured",
                detail=f"{missing_list} not set",
            )
        try:
            await anyio.to_thread.run_sync(self._ping_sync)
            self._startup_error = None
            return DependencyHealth(status="healthy")
        except Exception as exc:
            detail = self._sanitize_error(exc)
            self._startup_error = detail
            logger.warning("MySQL health check failed: %s", detail)
            return DependencyHealth(status="unhealthy", detail=detail)
