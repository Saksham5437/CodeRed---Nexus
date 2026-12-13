from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    usage: dict[str, int] | None = None
    raw: dict[str, Any] | None = None


class LLMProvider(ABC):
    """Abstract provider contract for enterprise LLM integrations."""

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 1024,
    ) -> LLMResponse:
        """Generate a completion from the configured LLM provider."""
