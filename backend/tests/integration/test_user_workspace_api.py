from collections.abc import Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth.security import create_access_token, hash_password
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.main import create_application
from app.models import Base
from app.models.user import User


@pytest.fixture
async def workspace_harness():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)

    session_factory = sessionmaker(
        bind=engine,
        class_=Session,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    test_settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        MYSQL_HOST="",
        JWT_SECRET_KEY="phase04-integration-test-secret-minimum-length",
    )
    app = create_application(settings=test_settings)

    def override_db_session() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = lambda: test_settings

    with session_factory() as db:
        user_a = User(
            full_name="Ada Lovelace",
            email="ada@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        user_b = User(
            full_name="Alan Turing",
            email="alan@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        db.add_all([user_a, user_b])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)

    token_a = create_access_token(str(user_a.id), "user", test_settings)
    token_b = create_access_token(str(user_b.id), "user", test_settings)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield {
            "client": client,
            "token_a": token_a,
            "token_b": token_b,
            "headers_a": {"Authorization": f"Bearer {token_a}"},
            "headers_b": {"Authorization": f"Bearer {token_b}"},
        }

    engine.dispose()


async def test_requires_authentication_on_user_endpoints(workspace_harness) -> None:
    client: AsyncClient = workspace_harness["client"]

    for path in (
        "/api/v1/workspaces",
        "/api/v1/dashboard/overview",
        "/api/v1/dashboard/activity",
        "/api/v1/users/me",
        "/api/v1/notifications",
        "/api/v1/search?q=core",
    ):
        res = await client.get(path)
        assert res.status_code == 401


async def test_workspace_crud_switching_authorization_and_empty_states(workspace_harness) -> None:
    client: AsyncClient = workspace_harness["client"]
    headers_a = workspace_harness["headers_a"]
    headers_b = workspace_harness["headers_b"]

    empty_overview = await client.get("/api/v1/dashboard/overview", headers=headers_a)
    assert empty_overview.status_code == 200
    empty_body = empty_overview.json()
    assert empty_body["user_first_name"] == "Ada"
    assert empty_body["active_workspace"] is None
    assert empty_body["workspace_count"] == 0
    assert empty_body["metrics"]["graph_connected"] is False
    assert empty_body["metrics"]["total_entities"] is None

    ws1_res = await client.post(
        "/api/v1/workspaces",
        headers=headers_a,
        json={"name": "Core Banking Graph", "description": "COBOL & MySQL lineage"},
    )
    assert ws1_res.status_code == 201
    ws1 = ws1_res.json()
    assert ws1["is_active_context"] is True
    assert ws1["graph_status"] == "disconnected"

    ws2_res = await client.post(
        "/api/v1/workspaces",
        headers=headers_a,
        json={"name": "Payment Gateway", "description": "Settlement flows"},
    )
    assert ws2_res.status_code == 201
    ws2 = ws2_res.json()

    assert (await client.get(f"/api/v1/workspaces/{ws1['id']}", headers=headers_b)).status_code == 403
    assert (
        await client.patch(
            f"/api/v1/workspaces/{ws1['id']}",
            headers=headers_b,
            json={"name": "Hijacked"},
        )
    ).status_code == 403
    assert (
        await client.post(f"/api/v1/workspaces/{ws1['id']}/activate", headers=headers_b)
    ).status_code == 403
    assert (
        await client.delete(f"/api/v1/workspaces/{ws1['id']}", headers=headers_b)
    ).status_code == 403

    activate_res = await client.post(
        f"/api/v1/workspaces/{ws1['id']}/activate", headers=headers_a
    )
    assert activate_res.status_code == 200
    assert activate_res.json()["is_active_context"] is True

    patch_res = await client.patch(
        f"/api/v1/workspaces/{ws1['id']}",
        headers=headers_a,
        json={"name": "Core Banking v2", "description": "Updated lineage scope"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["name"] == "Core Banking v2"

    overview = await client.get("/api/v1/dashboard/overview", headers=headers_a)
    assert overview.status_code == 200
    assert overview.json()["active_workspace"]["id"] == ws1["id"]
    assert overview.json()["workspace_count"] == 2

    activity = await client.get("/api/v1/dashboard/activity", headers=headers_a)
    assert activity.status_code == 200
    assert len(activity.json()["items"]) >= 3

    del_res = await client.delete(f"/api/v1/workspaces/{ws1['id']}", headers=headers_a)
    assert del_res.status_code == 204

    list_res = await client.get("/api/v1/workspaces", headers=headers_a)
    assert list_res.status_code == 200
    assert len(list_res.json()["items"]) == 1
    assert list_res.json()["active_workspace_id"] == ws2["id"]


async def test_profile_preferences_notifications_and_search(workspace_harness) -> None:
    client: AsyncClient = workspace_harness["client"]
    headers_a = workspace_harness["headers_a"]
    headers_b = workspace_harness["headers_b"]

    await client.post(
        "/api/v1/workspaces",
        headers=headers_a,
        json={"name": "Settlement Topology", "description": "Enterprise payment systems"},
    )

    profile_res = await client.patch(
        "/api/v1/users/me",
        headers=headers_a,
        json={"full_name": "Ada Byron Lovelace"},
    )
    assert profile_res.status_code == 200
    assert profile_res.json()["full_name"] == "Ada Byron Lovelace"

    pref_res = await client.patch(
        "/api/v1/users/me/preferences",
        headers=headers_a,
        json={"notify_workspace_events": False, "compact_density": True},
    )
    assert pref_res.status_code == 200
    assert pref_res.json()["notify_workspace_events"] is False
    assert pref_res.json()["compact_density"] is True

    notif_res = await client.get("/api/v1/notifications", headers=headers_a)
    assert notif_res.status_code == 200
    notif_data = notif_res.json()
    assert notif_data["unread_count"] == 1
    notif_id = notif_data["items"][0]["id"]

    assert (
        await client.patch(f"/api/v1/notifications/{notif_id}/read", headers=headers_b)
    ).status_code == 403

    read_res = await client.patch(f"/api/v1/notifications/{notif_id}/read", headers=headers_a)
    assert read_res.status_code == 200
    assert read_res.json()["is_read"] is True

    dismiss_res = await client.delete(f"/api/v1/notifications/{notif_id}", headers=headers_a)
    assert dismiss_res.status_code == 204

    after_dismiss = await client.get("/api/v1/notifications", headers=headers_a)
    assert after_dismiss.json()["items"] == []

    search_a = await client.get("/api/v1/search?q=Settlement&scope=all", headers=headers_a)
    assert search_a.status_code == 200
    assert search_a.json()["graph_connected"] is False
    assert len(search_a.json()["items"]) == 1
    assert search_a.json()["items"][0]["title"] == "Settlement Topology"

    search_b = await client.get("/api/v1/search?q=Settlement&scope=all", headers=headers_b)
    assert search_b.status_code == 200
    assert search_b.json()["items"] == []
