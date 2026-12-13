from fastapi.testclient import TestClient

from app.config.settings import Settings
from app.main import create_application


def test_health_reports_unconfigured_dependencies_honestly() -> None:
    test_settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        MYSQL_HOST="",
        MYSQL_USER="",
        MYSQL_PASSWORD="",
        MYSQL_DATABASE="",
        NEO4J_URI="",
        NEO4J_USERNAME="",
        NEO4J_PASSWORD="",
        REDIS_URL="",
        JWT_SECRET_KEY="test-secret-key-for-unit-tests-only",
    )
    app = create_application(settings=test_settings)

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["dependencies"]["mysql"]["status"] == "unconfigured"
    assert body["dependencies"]["neo4j"]["status"] == "unconfigured"
    assert body["dependencies"]["redis"]["status"] == "unconfigured"
    assert "X-Request-ID" in response.headers


def test_openapi_docs_accessible() -> None:
    test_settings = Settings(_env_file=None, ENVIRONMENT="test")
    app = create_application(settings=test_settings)

    with TestClient(app) as client:
        docs_res = client.get("/docs")
        schema_res = client.get("/api/v1/openapi.json")

    assert docs_res.status_code == 200
    assert schema_res.status_code == 200
    assert schema_res.json()["info"]["title"] == test_settings.APP_NAME


def test_production_disables_docs_and_masks_dependency_details() -> None:
    test_settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        ENABLE_API_DOCS=True,
        JWT_SECRET_KEY="test-secret-key-for-unit-tests-only",
    )
    app = create_application(settings=test_settings)

    with TestClient(app) as client:
        docs_res = client.get("/docs")
        health_res = client.get("/api/v1/health")

    assert docs_res.status_code == 404
    assert health_res.status_code == 200
    assert health_res.json()["environment"] == "production"
    assert all(item["detail"] is None for item in health_res.json()["dependencies"].values())
    assert health_res.headers["X-Content-Type-Options"] == "nosniff"
    assert health_res.headers["X-Frame-Options"] == "DENY"
    assert "Strict-Transport-Security" in health_res.headers
