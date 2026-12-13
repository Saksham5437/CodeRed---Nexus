import pytest

from app.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.config.settings import Settings
from app.core.exceptions import UnauthorizedError


def test_password_hashing_and_verification() -> None:
    hashed = hash_password("EnterpriseGraph!2026")
    assert hashed != "EnterpriseGraph!2026"
    assert verify_password("EnterpriseGraph!2026", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_jwt_roundtrip_and_invalid_rejection() -> None:
    settings = Settings(
        ENVIRONMENT="test",
        JWT_SECRET_KEY="unit-test-jwt-secret-key-minimum-length",
    )
    token = create_access_token(subject="user-123", role="admin", settings=settings)
    decoded = decode_access_token(token, settings)

    assert decoded["sub"] == "user-123"
    assert decoded["role"] == "admin"

    with pytest.raises(UnauthorizedError):
        decode_access_token(f"{token}tampered", settings)
