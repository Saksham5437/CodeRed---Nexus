from datetime import datetime, timedelta, timezone
import smtplib
from unittest.mock import MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.settings import Settings, get_settings
from app.core.exceptions import ConfigurationError, EmailDeliveryError
from app.dependencies.container import get_db_session
from app.main import create_application
from app.models import Base
from app.models.user import EmailVerification
from app.services.email_service import (
    EmailPayload,
    EmailService,
    SMTPEmailProvider,
    build_email_provider,
)
from tests.integration.test_auth_flows import InMemoryEmailProvider


def _smtp_settings(**overrides: object) -> Settings:
    defaults: dict[str, object] = {
        "_env_file": None,
        "ENVIRONMENT": "development",
        "FRONTEND_URL": "http://127.0.0.1:5174",
        "JWT_SECRET_KEY": "test-jwt-secret-key-at-least-32-chars",
        "EMAIL_PROVIDER": "smtp",
        "SMTP_HOST": "smtp.gmail.com",
        "SMTP_PORT": 587,
        "SMTP_USERNAME": "sender@gmail.com",
        "SMTP_PASSWORD": "app_password_secret_123",
        "SMTP_FROM_EMAIL": "sender@gmail.com",
        "SMTP_FROM_NAME": "CodeRed",
        "SMTP_USE_TLS": True,
    }
    defaults.update(overrides)
    return Settings(**defaults)  # type: ignore[arg-type]


def test_verification_email_template_matches_codered_design_and_escapes_html() -> None:
    captured: list[EmailPayload] = []

    class CaptureProvider:
        def send(self, payload: EmailPayload):
            captured.append(payload)
            return MagicMock(sent=True, provider="capture")

    settings = _smtp_settings()
    service = EmailService(settings, provider=CaptureProvider())  # type: ignore[arg-type]
    service.send_verification_email(
        to_email="user@gmail.com",
        full_name="Ada <script>alert(1)</script>",
        verification_token="tok_verify_123",
    )

    assert len(captured) == 1
    mail = captured[0]
    assert mail.subject == "Verify your CodeRed account"
    assert "http://127.0.0.1:5174/verify-email?token=tok_verify_123" in mail.text_body
    assert mail.html_body is not None
    assert "Welcome aboard." in mail.html_body
    assert (
        "Your account has been created successfully. Verify your email address to activate your account and access your workspace."
        in mail.html_body
    )
    assert "VERIFY EMAIL ADDRESS" in mail.html_body
    assert "#0A0C0E" in mail.html_body
    assert "#101317" in mail.html_body
    assert "#EDE7DC" in mail.html_body
    assert "#E8913C" in mail.html_body
    assert "#2E6B72" in mail.html_body
    assert "<script>" not in mail.html_body
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in mail.html_body


def test_build_email_provider_blocks_dev_mailbox_and_unconfigured_in_production() -> None:
    prod_dev_mailbox = _smtp_settings(ENVIRONMENT="production", EMAIL_PROVIDER="dev_mailbox")
    with pytest.raises(ConfigurationError):
        build_email_provider(prod_dev_mailbox)

    prod_unconfigured = _smtp_settings(ENVIRONMENT="production", EMAIL_PROVIDER="unconfigured")
    with pytest.raises(ConfigurationError):
        build_email_provider(prod_unconfigured)

    missing_smtp = _smtp_settings(SMTP_HOST="", SMTP_FROM_EMAIL="")
    with pytest.raises(ConfigurationError):
        build_email_provider(missing_smtp)


def test_smtp_provider_starttls_delivery_and_formatted_sender() -> None:
    provider = SMTPEmailProvider(_smtp_settings())
    mock_server = MagicMock()
    mock_server.__enter__.return_value = mock_server
    mock_server.send_message.return_value = {}

    with patch("app.services.email_service.smtplib.SMTP", return_value=mock_server) as smtp_cls:
        result = provider.send(
            EmailPayload(
                to_email="recipient@gmail.com",
                subject="Verify your CodeRed account",
                text_body="Verify link",
                html_body="<p>Verify link</p>",
            )
        )

    assert result.sent is True
    assert result.provider == "smtp"
    smtp_cls.assert_called_once_with("smtp.gmail.com", 587, timeout=15)
    mock_server.starttls.assert_called_once()
    mock_server.login.assert_called_once_with("sender@gmail.com", "app_password_secret_123")
    sent_msg = mock_server.send_message.call_args[0][0]
    assert sent_msg["From"] == "CodeRed <sender@gmail.com>"
    assert sent_msg["To"] == "recipient@gmail.com"


def test_smtp_provider_ssl_port_465_and_error_classification() -> None:
    ssl_provider = SMTPEmailProvider(_smtp_settings(SMTP_PORT=465))
    mock_ssl = MagicMock()
    mock_ssl.__enter__.return_value = mock_ssl
    mock_ssl.send_message.return_value = {}

    with patch("app.services.email_service.smtplib.SMTP_SSL", return_value=mock_ssl):
        res = ssl_provider.send(
            EmailPayload(to_email="user@gmail.com", subject="Test", text_body="Hello")
        )
    assert res.sent is True

    # Auth error
    mock_auth_fail = MagicMock()
    mock_auth_fail.__enter__.return_value = mock_auth_fail
    mock_auth_fail.login.side_effect = smtplib.SMTPAuthenticationError(
        535, b"5.7.8 Username and Password not accepted app_password_secret_123"
    )
    with patch("app.services.email_service.smtplib.SMTP", return_value=mock_auth_fail):
        with pytest.raises(EmailDeliveryError) as exc_info:
            SMTPEmailProvider(_smtp_settings()).send(
                EmailPayload(to_email="u@gmail.com", subject="S", text_body="B")
            )
    assert exc_info.value.code == "EMAIL_AUTH_FAILED"
    assert "app_password_secret_123" not in exc_info.value.message

    # Connection failure
    with patch(
        "app.services.email_service.smtplib.SMTP",
        side_effect=smtplib.SMTPConnectError(421, b"Service not available"),
    ):
        with pytest.raises(EmailDeliveryError) as conn_exc:
            SMTPEmailProvider(_smtp_settings()).send(
                EmailPayload(to_email="u@gmail.com", subject="S", text_body="B")
            )
    assert conn_exc.value.code == "EMAIL_CONNECTION_FAILED"

    # Recipient rejected
    mock_refused = MagicMock()
    mock_refused.__enter__.return_value = mock_refused
    mock_refused.send_message.return_value = {"bad@gmail.com": (550, b"User unknown")}
    with patch("app.services.email_service.smtplib.SMTP", return_value=mock_refused):
        with pytest.raises(EmailDeliveryError) as rej_exc:
            SMTPEmailProvider(_smtp_settings()).send(
                EmailPayload(to_email="bad@gmail.com", subject="S", text_body="B")
            )
    assert rej_exc.value.code == "EMAIL_REJECTED"


async def test_resend_verification_invalidates_prior_token_and_fails_honestly_without_provider() -> None:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)

    settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        MYSQL_HOST="",
        JWT_SECRET_KEY="email-resend-test-secret-minimum-32-chars",
        AUTH_RECOVERY_RATE_LIMIT=10,
    )
    app = create_application(settings=settings)
    mailer = InMemoryEmailProvider()
    app.state.email_provider = mailer

    def override_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_settings] = lambda: settings

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Saksham",
                "email": "saksham@example.com",
                "password": "StrongPassword!2026",
                "confirm_password": "StrongPassword!2026",
                "accept_terms": True,
            },
        )
        assert reg.status_code == 201
        first_token = mailer.extract_last_token()

        # Unconfigured provider refuses to pretend resend succeeded
        app.state.email_provider = None
        unconfigured_resend = await client.post(
            "/api/v1/auth/resend-verification",
            json={"email": "saksham@example.com"},
        )
        assert unconfigured_resend.status_code == 503
        assert unconfigured_resend.json()["code"] == "EMAIL_PROVIDER_NOT_CONFIGURED"

        # Restore working provider -> resend generates new token and invalidates first token
        app.state.email_provider = mailer
        resend_ok = await client.post(
            "/api/v1/auth/resend-verification",
            json={"email": "saksham@example.com"},
        )
        assert resend_ok.status_code == 200
        assert resend_ok.json()["email_dispatched"] is True
        second_token = mailer.extract_last_token()
        assert second_token != first_token

        old_token_try = await client.post(
            "/api/v1/auth/verify-email",
            json={"token": first_token},
        )
        assert old_token_try.status_code == 400
        assert old_token_try.json()["code"] == "INVALID_VERIFICATION_TOKEN"

        # Force-expire check then issue fresh resend & verify
        with session_factory() as db:
            rows = db.query(EmailVerification).all()
            for r in rows:
                r.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
            db.commit()

        expired_try = await client.post(
            "/api/v1/auth/verify-email",
            json={"token": second_token},
        )
        assert expired_try.status_code == 400
        assert expired_try.json()["code"] == "EXPIRED_VERIFICATION_TOKEN"

        resend_again = await client.post(
            "/api/v1/auth/resend-verification",
            json={"email": "saksham@example.com"},
        )
        assert resend_again.status_code == 200
        third_token = mailer.extract_last_token()

        verify_ok = await client.post(
            "/api/v1/auth/verify-email",
            json={"token": third_token},
        )
        assert verify_ok.status_code == 200

        login_ok = await client.post(
            "/api/v1/auth/login",
            json={"email": "saksham@example.com", "password": "StrongPassword!2026"},
        )
        assert login_ok.status_code == 200

    engine.dispose()
