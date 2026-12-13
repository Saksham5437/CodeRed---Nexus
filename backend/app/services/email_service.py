import json
import smtplib
import ssl
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage as MimeEmailMessage
from email.utils import formataddr
from pathlib import Path

from fastapi import status

from app.config.settings import Settings
from app.core.exceptions import ConfigurationError, EmailDeliveryError
from app.core.logging import get_logger
from app.services.email_templates import (
    render_password_reset_email_html,
    render_verification_email_html,
)

logger = get_logger(__name__)


@dataclass(frozen=True)
class EmailPayload:
    to_email: str
    subject: str
    text_body: str
    html_body: str | None = None


@dataclass(frozen=True)
class EmailDeliveryResult:
    sent: bool
    provider: str
    detail: str | None = None


class EmailProvider(ABC):
    """Abstract email delivery provider contract."""

    @abstractmethod
    def send(self, payload: EmailPayload) -> EmailDeliveryResult:
        """Deliver an email message through the configured transport."""


class UnconfiguredEmailProvider(EmailProvider):
    """Explicit provider used when no transactional email transport is configured."""

    def send(self, payload: EmailPayload) -> EmailDeliveryResult:
        logger.warning(
            "Email delivery skipped for %s (%s): EMAIL_PROVIDER is not configured.",
            payload.to_email,
            payload.subject,
        )
        return EmailDeliveryResult(
            sent=False,
            provider="unconfigured",
            detail="Email provider is not configured.",
        )


class SMTPEmailProvider(EmailProvider):
    """SMTP transactional email provider supporting TLS (STARTTLS) and SSL."""

    def __init__(self, settings: Settings) -> None:
        if not settings.SMTP_HOST.strip() or not settings.SMTP_FROM_EMAIL.strip():
            raise ConfigurationError(
                "SMTP_HOST and SMTP_FROM_EMAIL must be configured when EMAIL_PROVIDER=smtp."
            )
        self._host = settings.SMTP_HOST.strip()
        self._port = settings.SMTP_PORT
        self._username = settings.SMTP_USERNAME.strip()
        self._password = settings.SMTP_PASSWORD
        self._from_email = settings.SMTP_FROM_EMAIL.strip()
        self._from_name = settings.SMTP_FROM_NAME.strip()
        self._use_tls = settings.SMTP_USE_TLS

    def _sanitize_error(self, exc: Exception) -> str:
        raw = str(exc)
        if self._password:
            raw = raw.replace(self._password, "***")
        return raw

    def send(self, payload: EmailPayload) -> EmailDeliveryResult:
        msg = MimeEmailMessage()
        msg["Subject"] = payload.subject
        msg["From"] = (
            formataddr((self._from_name, self._from_email))
            if self._from_name
            else self._from_email
        )
        msg["To"] = payload.to_email
        msg.set_content(payload.text_body)
        if payload.html_body:
            msg.add_alternative(payload.html_body, subtype="html")

        try:
            ssl_context = ssl.create_default_context()
            if self._port == 465:
                with smtplib.SMTP_SSL(
                    self._host,
                    self._port,
                    timeout=15,
                    context=ssl_context,
                ) as server:
                    server.ehlo()
                    if self._username and self._password:
                        server.login(self._username, self._password)
                    refused = server.send_message(msg)
            else:
                with smtplib.SMTP(self._host, self._port, timeout=15) as server:
                    server.ehlo()
                    if self._use_tls:
                        server.starttls(context=ssl_context)
                        server.ehlo()
                    if self._username and self._password:
                        server.login(self._username, self._password)
                    refused = server.send_message(msg)

            if refused:
                logger.error(
                    "SMTP provider refused recipient(s) %s (%s): %s",
                    list(refused.keys()),
                    payload.subject,
                    refused,
                )
                raise EmailDeliveryError(
                    "Email was rejected by the SMTP provider.",
                    code="EMAIL_REJECTED",
                    status_code=status.HTTP_502_BAD_GATEWAY,
                )

            logger.info(
                "SMTP email accepted by %s:%s for %s (%s)",
                self._host,
                self._port,
                payload.to_email,
                payload.subject,
            )
            return EmailDeliveryResult(
                sent=True,
                provider="smtp",
                detail=f"Accepted by SMTP server {self._host}:{self._port}",
            )
        except EmailDeliveryError:
            raise
        except smtplib.SMTPAuthenticationError as exc:
            detail = self._sanitize_error(exc)
            logger.error(
                "SMTP authentication failed against %s:%s for %s: %s",
                self._host,
                self._port,
                payload.to_email,
                detail,
            )
            raise EmailDeliveryError(
                "SMTP authentication failed. Verify SMTP_USERNAME and SMTP_PASSWORD.",
                code="EMAIL_AUTH_FAILED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            ) from exc
        except (
            smtplib.SMTPRecipientsRefused,
            smtplib.SMTPSenderRefused,
            smtplib.SMTPDataError,
        ) as exc:
            detail = self._sanitize_error(exc)
            logger.error(
                "SMTP server rejected email for %s (%s): %s",
                payload.to_email,
                payload.subject,
                detail,
            )
            raise EmailDeliveryError(
                "Email delivery was rejected by the SMTP provider.",
                code="EMAIL_REJECTED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            ) from exc
        except (
            smtplib.SMTPConnectError,
            smtplib.SMTPServerDisconnected,
            TimeoutError,
            OSError,
            ssl.SSLError,
        ) as exc:
            detail = self._sanitize_error(exc)
            logger.error(
                "SMTP connection failure (%s:%s) while sending to %s: %s",
                self._host,
                self._port,
                payload.to_email,
                detail,
            )
            raise EmailDeliveryError(
                f"Failed to connect to SMTP server ({self._host}:{self._port}).",
                code="EMAIL_CONNECTION_FAILED",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            ) from exc
        except smtplib.SMTPException as exc:
            detail = self._sanitize_error(exc)
            logger.error(
                "SMTP error while sending to %s (%s): %s",
                payload.to_email,
                payload.subject,
                detail,
            )
            raise EmailDeliveryError(
                "Email provider returned an unexpected SMTP failure.",
                code="EMAIL_REJECTED",
                status_code=status.HTTP_502_BAD_GATEWAY,
            ) from exc


class DevMailboxEmailProvider(EmailProvider):
    """Development-only file sink so local developers can inspect verification links safely."""

    def __init__(self, mailbox_path: str) -> None:
        self._path = Path(mailbox_path)

    def send(self, payload: EmailPayload) -> EmailDeliveryResult:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "to": payload.to_email,
            "subject": payload.subject,
            "text_body": payload.text_body,
            "html_body": payload.html_body,
        }
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
        logger.info("Recorded development email for %s in %s", payload.to_email, self._path)
        return EmailDeliveryResult(
            sent=True,
            provider="dev_mailbox",
            detail=f"Recorded in development mailbox ({self._path})",
        )


def build_email_provider(settings: Settings) -> EmailProvider:
    if settings.EMAIL_PROVIDER == "smtp":
        return SMTPEmailProvider(settings)
    if settings.EMAIL_PROVIDER == "dev_mailbox":
        if settings.ENVIRONMENT not in ("development", "test"):
            raise ConfigurationError(
                "dev_mailbox email provider is not allowed in staging or production; configure EMAIL_PROVIDER=smtp."
            )
        return DevMailboxEmailProvider(settings.DEV_MAILBOX_PATH)
    if settings.ENVIRONMENT == "production":
        raise ConfigurationError(
            "Production environment requires an explicit email provider (EMAIL_PROVIDER=smtp)."
        )
    return UnconfiguredEmailProvider()


class EmailService:
    """High-level transactional email dispatcher for authentication workflows."""

    def __init__(self, settings: Settings, provider: EmailProvider | None = None) -> None:
        self._settings = settings
        self._provider = provider or build_email_provider(settings)

    @property
    def is_configured(self) -> bool:
        return not isinstance(self._provider, UnconfiguredEmailProvider)

    def send_verification_email(
        self,
        *,
        to_email: str,
        full_name: str,
        verification_token: str,
    ) -> EmailDeliveryResult:
        base_url = self._settings.FRONTEND_URL.split(",")[0].strip().rstrip("/")
        verify_link = f"{base_url}/verify-email?token={verification_token}"
        brand_name = self._settings.SMTP_FROM_NAME.strip() or "CodeRed"
        payload = EmailPayload(
            to_email=to_email,
            subject="Verify your CodeRed account",
            text_body=(
                f"Welcome aboard.\n\n"
                f"Hello {full_name},\n\n"
                "Your account has been created successfully. Verify your email address to activate "
                "your account and access your workspace:\n"
                f"{verify_link}\n\n"
                f"Expiration notice: This link expires in {self._settings.EMAIL_VERIFICATION_EXPIRE_HOURS} hours "
                "and can only be used once."
            ),
            html_body=render_verification_email_html(
                full_name=full_name,
                verify_link=verify_link,
                expire_hours=self._settings.EMAIL_VERIFICATION_EXPIRE_HOURS,
                brand_name=brand_name,
            ),
        )
        return self._provider.send(payload)

    def send_password_reset_email(
        self,
        *,
        to_email: str,
        full_name: str,
        reset_token: str,
    ) -> EmailDeliveryResult:
        base_url = self._settings.FRONTEND_URL.split(",")[0].strip().rstrip("/")
        reset_link = f"{base_url}/reset-password?token={reset_token}"
        brand_name = self._settings.SMTP_FROM_NAME.strip() or "CodeRed"
        payload = EmailPayload(
            to_email=to_email,
            subject=f"Reset your {brand_name} password",
            text_body=(
                f"Hello {full_name},\n\n"
                f"Reset your password by visiting:\n{reset_link}\n\n"
                f"This link expires in {self._settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes. "
                "If you did not request a password reset, you can ignore this email."
            ),
            html_body=render_password_reset_email_html(
                full_name=full_name,
                reset_link=reset_link,
                expire_minutes=self._settings.PASSWORD_RESET_EXPIRE_MINUTES,
                brand_name=brand_name,
            ),
        )
        return self._provider.send(payload)
