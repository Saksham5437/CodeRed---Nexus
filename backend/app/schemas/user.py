import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserProfileUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(min_length=2, max_length=120)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned


class UserPreferencesOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    active_workspace_id: uuid.UUID | None
    notify_security_alerts: bool
    notify_workspace_events: bool
    compact_density: bool
    updated_at: datetime


class UserPreferencesUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    notify_security_alerts: bool | None = None
    notify_workspace_events: bool | None = None
    compact_density: bool | None = None


class UserSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None
    is_current: bool = False
