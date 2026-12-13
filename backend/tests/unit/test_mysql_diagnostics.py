from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import OperationalError

from app.config.settings import Settings
from app.core.exceptions import ConfigurationError
from app.core.mysql import MySQLManager
from app.main import create_application


def test_settings_constructs_pymysql_driver_url() -> None:
    settings = Settings(
        _env_file=None,
        MYSQL_HOST="127.0.0.1",
        MYSQL_PORT=3306,
        MYSQL_USER="dev_user",
        MYSQL_PASSWORD="secret",
        MYSQL_DATABASE="codered_db",
    )
    assert settings.is_mysql_configured is True
    url = settings.mysql_url
    assert url is not None
    assert url.drivername == "mysql+pymysql"
    assert url.host == "127.0.0.1"
    assert url.port == 3306
    assert url.database == "codered_db"
    assert settings.missing_mysql_fields == []


def test_settings_resolves_backend_env_file_path() -> None:
    backend_env = str((Path(__file__).resolve().parents[2] / ".env"))
    env_files = Settings.model_config.get("env_file")
    assert isinstance(env_files, tuple)
    assert backend_env in env_files


def test_mysql_manager_reports_exact_missing_env_fields() -> None:
    settings = Settings(
        _env_file=None,
        MYSQL_HOST="127.0.0.1",
        MYSQL_PORT=3306,
        MYSQL_USER="",
        MYSQL_PASSWORD="",
        MYSQL_DATABASE="",
    )
    manager = MySQLManager(settings)
    manager.connect()
    assert manager.is_configured is False
    assert manager.startup_error is not None
    assert "MYSQL_USER" in manager.startup_error
    assert "MYSQL_DATABASE" in manager.startup_error

    with pytest.raises(ConfigurationError) as exc_info:
        next(manager.get_session())
    assert "MYSQL_USER" in exc_info.value.message


def test_mysql_manager_surfaces_exact_connection_failure_on_startup_and_request() -> None:
    settings = Settings(
        _env_file=None,
        MYSQL_HOST="127.0.0.1",
        MYSQL_PORT=3306,
        MYSQL_USER="codered_user",
        MYSQL_PASSWORD="super_secret_pw",
        MYSQL_DATABASE="codered_db",
        JWT_SECRET_KEY="test-secret-key-for-unit-tests-only",
    )

    simulated_error = OperationalError(
        "SELECT 1",
        {},
        Exception("(1045, \"Access denied for user 'codered_user'@'127.0.0.1' (using password: YES)\")"),
    )

    with (
        patch.object(MySQLManager, "_ping_sync", side_effect=simulated_error),
        patch(
            "app.repositories.user_repository.UserRepository.get_by_email",
            side_effect=simulated_error,
        ),
    ):
        app = create_application(settings=settings)
        with TestClient(app) as client:
            health = client.get("/api/v1/health")
            assert health.status_code == 200
            body = health.json()
            assert body["dependencies"]["mysql"]["status"] == "unhealthy"
            assert "1045" in body["dependencies"]["mysql"]["detail"]
            assert "Access denied" in body["dependencies"]["mysql"]["detail"]
            assert "super_secret_pw" not in body["dependencies"]["mysql"]["detail"]

            register_res = client.post(
                "/api/v1/auth/register",
                json={
                    "full_name": "Test User",
                    "email": "test@example.com",
                    "password": "StrongPassword123!",
                    "confirm_password": "StrongPassword123!",
                    "accept_terms": True,
                },
            )
            assert register_res.status_code == 503
            reg_body = register_res.json()
            assert reg_body["code"] == "CONFIGURATION_ERROR"
            assert "Access denied" in reg_body["message"]
            assert "super_secret_pw" not in reg_body["message"]
