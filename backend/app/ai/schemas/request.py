import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _sanitize_user_text(value: str) -> str:
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", value).strip()
    return cleaned


class AssistantQueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)
    question: str = Field(min_length=2, max_length=1500)
    conversation_id: str | None = Field(default=None, max_length=64)
    selected_entity_id: str | None = Field(default=None, max_length=128)
    max_depth: int = Field(default=3, ge=1, le=5)

    @field_validator("question")
    @classmethod
    def clean_question(cls, value: str) -> str:
        cleaned = _sanitize_user_text(value)
        if len(cleaned) < 2:
            raise ValueError("Question must contain at least 2 printable characters.")
        return cleaned


class CreateConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    workspace_id: str = Field(min_length=1, max_length=64)
    title: str = Field(default="New Intelligence Session", min_length=1, max_length=160)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        cleaned = _sanitize_user_text(value)
        return cleaned or "New Intelligence Session"


class RenameConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=160)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        cleaned = _sanitize_user_text(value)
        if not cleaned:
            raise ValueError("Conversation title cannot be empty.")
        return cleaned
