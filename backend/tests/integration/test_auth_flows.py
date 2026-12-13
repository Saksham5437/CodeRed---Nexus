from collections.abc import Generator
from datetime import datetime, timedelta, timezone
import re

import pytest
from fastapi import Depends
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth.dependencies import require_roles
from app.auth.security import create_access_token, hash_password
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.main import create_application
from app.models import Base
from app.models.user import EmailVerification, PasswordReset, User
from app.schemas.auth import UserRole
from app.services.email_service import EmailDeliveryResult, EmailPayload, EmailProvider


class InMemoryEmailProvider(EmailProvider):
    """Captures sent emails in memory during integration tests."""

    def __init__(self) -> None:
        self.sent: list[EmailPayload] = []

    def send(self, payload: EmailPayload) -> EmailDeliveryResult:
        self.sent.append(payload)
        return EmailDeliveryResult(sent=True, provider="test_memory")

    def extract_last_token(self) -> str:
        assert self.sent, "Expected at least one email to have been sent"
        match = re.search(r"token=([A-Za-z0-9_\-]+)", self.sent[-1].text_body)
        assert match is not None, "Token not found in email body"
        return match.group(1)


@pytest.fixture
async def auth_harness():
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
        JWT_SECRET_KEY="integration-test-jwt-secret-key-minimum-length",
        AUTH_LOGIN_RATE_LIMIT=10,
        AUTH_REGISTER_RATE_LIMIT=10,
        AUTH_RECOVERY_RATE_LIMIT=10,
    )
    app = create_application(settings=test_settings)
    email_capture = InMemoryEmailProvider()
    app.state.email_provider = email_capture

    # Mount minimal RBAC test routes strictly on the test app instance
    @app.get("/api/v1/test-rbac/user", dependencies=[Depends(require_roles(UserRole.USER, UserRole.ADMIN))])
    def user_only_probe():
        return {"scope": "user"}

    @app.get("/api/v1/test-rbac/admin", dependencies=[Depends(require_roles(UserRole.ADMIN))])
    def admin_only_probe():
        return {"scope": "admin"}

    def override_db_session() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_db_session
    app.dependency_overrides[get_settings] = lambda: test_settings

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield {
            "app": app,
            "client": client,
            "settings": test_settings,
            "session_factory": session_factory,
            "emails": email_capture,
        }

    engine.dispose()


async def test_registration_verification_login_rotation_and_logout(auth_harness) -> None:
    client: AsyncClient = auth_harness["client"]
    emails: InMemoryEmailProvider = auth_harness["emails"]

    # 1. Reject weak password, mismatch, invalid email, and client-supplied role
    weak_res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ada Lovelace",
            "email": "not-an-email",
            "password": "short",
            "confirm_password": "other",
            "accept_terms": True,
        },
    )
    assert weak_res.status_code == 422

    role_injection = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "StrongPassword!2026",
            "confirm_password": "StrongPassword!2026",
            "accept_terms": True,
            "role": "admin",
        },
    )
    assert role_injection.status_code == 422

    # 2. Successful registration creates unverified USER and sends verification email
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ada Lovelace",
            "email": "Ada@example.com",
            "password": "StrongPassword!2026",
            "confirm_password": "StrongPassword!2026",
            "accept_terms": True,
        },
    )
    assert reg_res.status_code == 201
    reg_body = reg_res.json()
    assert reg_body["email"] == "ada@example.com"
    assert reg_body["email_dispatched"] is True
    assert "token" not in str(reg_body)

    # 3. Duplicate registration is blocked
    dup_res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ada Duplicate",
            "email": "ada@example.com",
            "password": "StrongPassword!2026",
            "confirm_password": "StrongPassword!2026",
            "accept_terms": True,
        },
    )
    assert dup_res.status_code == 409

    # 4. Unverified account cannot log in
    unverified_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "ada@example.com", "password": "StrongPassword!2026"},
    )
    assert unverified_login.status_code == 403
    assert unverified_login.json()["code"] == "EMAIL_NOT_VERIFIED"

    # 5. Verify email with captured token, and ensure single-use
    verify_token = emails.extract_last_token()
    verify_res = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": verify_token},
    )
    assert verify_res.status_code == 200

    reuse_verify = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": verify_token},
    )
    assert reuse_verify.status_code == 400

    # 6. Incorrect password returns generic 401
    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "ada@example.com", "password": "WrongPassword!2026"},
    )
    assert bad_login.status_code == 401
    assert bad_login.json()["message"] == "Invalid email or password."

    # 7. Successful login issues access token + HttpOnly refresh cookie + CSRF cookie
    login_res = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "ada@example.com",
            "password": "StrongPassword!2026",
            "remember_me": True,
        },
    )
    assert login_res.status_code == 200
    login_data = login_res.json()
    access_token = login_data["access_token"]
    assert login_data["user"]["role"] == "user"
    assert "kg_refresh_token" in client.cookies
    assert "kg_csrf_token" in client.cookies

    # 8. /me and RBAC enforcement
    me_res = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "ada@example.com"

    user_scope_res = await client.get(
        "/api/v1/test-rbac/user",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert user_scope_res.status_code == 200

    admin_denied_res = await client.get(
        "/api/v1/test-rbac/admin",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert admin_denied_res.status_code == 403

    # 9. Refresh requires CSRF header and rotates refresh token
    no_csrf_refresh = await client.post("/api/v1/auth/refresh")
    assert no_csrf_refresh.status_code == 403

    old_refresh_cookie = client.cookies["kg_refresh_token"]
    csrf_cookie = client.cookies["kg_csrf_token"]

    refresh_res = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": csrf_cookie},
    )
    assert refresh_res.status_code == 200
    new_refresh_cookie = client.cookies["kg_refresh_token"]
    assert new_refresh_cookie != old_refresh_cookie

    # 10. Logout revokes session and clears cookies
    new_csrf = client.cookies["kg_csrf_token"]
    logout_res = await client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": new_csrf},
    )
    assert logout_res.status_code == 200
    assert "kg_refresh_token" not in client.cookies

    # Replaying revoked token fails 401
    client.cookies.set("kg_refresh_token", new_refresh_cookie)
    client.cookies.set("kg_csrf_token", new_csrf)
    revoked_refresh = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": new_csrf},
    )
    assert revoked_refresh.status_code == 401


async def test_expired_access_token_and_admin_rbac(auth_harness) -> None:
    client: AsyncClient = auth_harness["client"]
    settings: Settings = auth_harness["settings"]
    session_factory = auth_harness["session_factory"]

    with session_factory() as db:
        admin = User(
            full_name="System Admin",
            email="admin@example.com",
            password_hash=hash_password("AdminStrong!2026"),
            role=UserRole.ADMIN.value,
            is_active=True,
            is_verified=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)

    # Expired access token rejected
    expired = create_access_token(
        subject=str(admin.id),
        role="admin",
        settings=settings,
        expires_delta=timedelta(seconds=-10),
    )
    expired_res = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired}"},
    )
    assert expired_res.status_code == 401

    # Unauthenticated admin probe rejected
    unauth_admin = await client.get("/api/v1/test-rbac/admin")
    assert unauth_admin.status_code == 401

    # Valid admin login succeeds on admin RBAC endpoint
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminStrong!2026"},
    )
    assert login_res.status_code == 200
    admin_token = login_res.json()["access_token"]
    assert login_res.json()["user"]["role"] == "admin"

    admin_ok = await client.get(
        "/api/v1/test-rbac/admin",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert admin_ok.status_code == 200
    assert admin_ok.json()["scope"] == "admin"


async def test_password_recovery_expired_token_and_reset_revokes_sessions(auth_harness) -> None:
    client: AsyncClient = auth_harness["client"]
    emails: InMemoryEmailProvider = auth_harness["emails"]
    session_factory = auth_harness["session_factory"]

    with session_factory() as db:
        user = User(
            full_name="Grace Hopper",
            email="grace@example.com",
            password_hash=hash_password("InitialPass!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    # Establish active session first
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "grace@example.com", "password": "InitialPass!2026"},
    )
    assert login_res.status_code == 200
    old_refresh = client.cookies["kg_refresh_token"]
    old_csrf = client.cookies["kg_csrf_token"]

    # Forgot password for unknown email still returns generic 200
    unknown_forgot = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )
    assert unknown_forgot.status_code == 200

    # Forgot password for existing user sends reset token
    forgot_res = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "grace@example.com"},
    )
    assert forgot_res.status_code == 200
    reset_token = emails.extract_last_token()

    # Manually expire the reset token to verify expiration handling
    with session_factory() as db:
        from sqlalchemy import update

        db.execute(
            update(PasswordReset).values(
                expires_at=datetime.now(timezone.utc) - timedelta(minutes=5)
            )
        )
        db.commit()

    expired_reset = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": reset_token,
            "new_password": "UpdatedPass!2026",
            "confirm_password": "UpdatedPass!2026",
        },
    )
    assert expired_reset.status_code == 400
    assert expired_reset.json()["code"] == "EXPIRED_RESET_TOKEN"

    # Request a fresh reset token and reset successfully
    await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "grace@example.com"},
    )
    fresh_token = emails.extract_last_token()

    ok_reset = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": fresh_token,
            "new_password": "UpdatedPass!2026",
            "confirm_password": "UpdatedPass!2026",
        },
    )
    assert ok_reset.status_code == 200

    # Prior session was invalidated on password reset
    client.cookies.set("kg_refresh_token", old_refresh)
    client.cookies.set("kg_csrf_token", old_csrf)
    stale_refresh = await client.post(
        "/api/v1/auth/refresh",
        headers={"X-CSRF-Token": old_csrf},
    )
    assert stale_refresh.status_code == 401

    # Old password fails, new password succeeds
    old_pw_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "grace@example.com", "password": "InitialPass!2026"},
    )
    assert old_pw_login.status_code == 401

    new_pw_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "grace@example.com", "password": "UpdatedPass!2026"},
    )
    assert new_pw_login.status_code == 200


async def test_rate_limiting_and_unconfigured_email_honesty(auth_harness) -> None:
    client: AsyncClient = auth_harness["client"]
    app = auth_harness["app"]
    app.state.email_provider = None  # defaults to UnconfiguredEmailProvider

    reg_res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Unconfigured Mail",
            "email": "nomail@example.com",
            "password": "StrongPassword!2026",
            "confirm_password": "StrongPassword!2026",
            "accept_terms": True,
        },
    )
    assert reg_res.status_code == 201
    assert reg_res.json()["email_dispatched"] is False

    # Trigger login rate limit (configured to 10 in fixture)
    for _ in range(10):
        res = await client.post(
            "/api/v1/auth/login",
            json={"email": "nomail@example.com", "password": "Wrong!Password1"},
        )
        assert res.status_code == 401

    limited = await client.post(
        "/api/v1/auth/login",
        json={"email": "nomail@example.com", "password": "Wrong!Password1"},
    )
    assert limited.status_code == 429
    assert limited.json()["code"] == "RATE_LIMIT_EXCEEDED"
