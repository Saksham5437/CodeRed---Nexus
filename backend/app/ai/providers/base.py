from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from fastapi import status

from app.core.exceptions import AppError


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    provider: str = "custom"
    usage: dict[str, int] | None = None
    raw: dict[str, Any] | None = None


class LLMProviderError(AppError):
    """Raised when an external LLM provider fails, times out, or rejects credentials."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "LLM_PROVIDER_ERROR",
        status_code: int = status.HTTP_502_BAD_GATEWAY,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            message=message,
            code=code,
            status_code=status_code,
            details=details,
        )


class LLMProvider(ABC):
    """Abstract provider contract for enterprise LLM integrations."""

    @property
    def provider_name(self) -> str:
        return "custom"

    @property
    def model_name(self) -> str:
        return "unknown"

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Generate a completion from the configured LLM provider."""
