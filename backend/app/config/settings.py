from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ROOT_DIR = _BACKEND_DIR.parent


class Settings(BaseSettings):
    """Centralized environment-driven application settings."""

    model_config = SettingsConfigDict(
        env_file=(str(_ROOT_DIR / ".env"), str(_BACKEND_DIR / ".env"), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Intelligent Knowledge Graph Platform"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: Literal["development", "staging", "production", "test"] = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    API_V1_PREFIX: str = "/api/v1"
    ENABLE_API_DOCS: bool = True
    MAX_REQUEST_BODY_BYTES: int = 12 * 1024 * 1024
    TRUST_PROXY_HEADERS: bool = False

    # Service URLs
    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8000"

    # MySQL 8.x (read exclusively from env)
    MYSQL_HOST: str = Field(default="")
    MYSQL_PORT: int = Field(default=3306)
    MYSQL_USER: str = Field(default="")
    MYSQL_PASSWORD: str = Field(default="")
    MYSQL_DATABASE: str = Field(default="")

    # Neo4j (read exclusively from env)
    NEO4J_URI: str = Field(default="")
    NEO4J_USERNAME: str = Field(default="")
    NEO4J_PASSWORD: str = Field(default="")
    NEO4J_QUERY_TIMEOUT_SECONDS: float = Field(default=10.0)

    # Redis (read exclusively from env)
    REDIS_URL: str = Field(default="")

    # Security / JWT / Cookies / CSRF
    JWT_SECRET_KEY: str = Field(default="")
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_REMEMBER_DAYS: int = 14
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    REFRESH_COOKIE_NAME: str = "kg_refresh_token"
    CSRF_COOKIE_NAME: str = "kg_csrf_token"
    CSRF_HEADER_NAME: str = "X-CSRF-Token"

    # Rate Limiting
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    AUTH_LOGIN_RATE_LIMIT: int = 10
    AUTH_REGISTER_RATE_LIMIT: int = 5
    AUTH_RECOVERY_RATE_LIMIT: int = 5

    # Email Delivery
    EMAIL_PROVIDER: Literal["unconfigured", "smtp", "dev_mailbox"] = "unconfigured"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "CodeRed"
    SMTP_USE_TLS: bool = True
    DEV_MAILBOX_PATH: str = ".dev_mailbox.jsonl"

    # AI / LLM Provider
    LLM_PROVIDER: str = Field(default="")
    LLM_API_KEY: str = Field(default="")
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_BASE_URL: str = Field(default="")
    LLM_TIMEOUT_SECONDS: float = Field(default=30.0)
    AI_RATE_LIMIT_PER_MINUTE: int = Field(default=20)

    @field_validator("LOG_LEVEL")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        return value.upper()

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.FRONTEND_URL.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def docs_enabled(self) -> bool:
        return self.ENABLE_API_DOCS and not self.is_production

    @property
    def secure_cookies(self) -> bool:
        return self.COOKIE_SECURE or self.is_production

    @property
    def cors_methods(self) -> list[str]:
        return ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]

    @property
    def cors_headers(self) -> list[str]:
        return ["Authorization", "Content-Type", "X-CSRF-Token", "X-Request-ID"]

    @property
    def missing_mysql_fields(self) -> list[str]:
        missing: list[str] = []
        if not self.MYSQL_HOST.strip():
            missing.append("MYSQL_HOST")
        if not self.MYSQL_USER.strip():
            missing.append("MYSQL_USER")
        if not self.MYSQL_DATABASE.strip():
            missing.append("MYSQL_DATABASE")
        return missing

    @property
    def is_mysql_configured(self) -> bool:
        return len(self.missing_mysql_fields) == 0

    @property
    def is_smtp_configured(self) -> bool:
        return (
            self.EMAIL_PROVIDER == "smtp"
            and bool(self.SMTP_HOST.strip())
            and bool(self.SMTP_FROM_EMAIL.strip())
        )

    @property
    def is_llm_configured(self) -> bool:
        provider = self.LLM_PROVIDER.strip().lower()
        if not provider:
            return False
        if provider == "ollama":
            return bool(self.LLM_MODEL.strip())
        return bool(self.LLM_API_KEY.strip() and self.LLM_MODEL.strip())

    @property
    def mysql_url(self) -> URL | None:
        if not self.is_mysql_configured:
            return None
        return URL.create(
            drivername="mysql+pymysql",
            username=self.MYSQL_USER.strip(),
            password=self.MYSQL_PASSWORD,
            host=self.MYSQL_HOST.strip(),
            port=self.MYSQL_PORT,
            database=self.MYSQL_DATABASE.strip(),
            query={"charset": "utf8mb4"},
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
