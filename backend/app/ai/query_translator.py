from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TranslatedGraphQuery:
    cypher: str
    parameters: dict[str, Any]
    intent: str


class GraphQueryTranslator(ABC):
    """Contract for translating natural language questions into safe Cypher queries."""

    @abstractmethod
    async def translate(
        self,
        question: str,
        *,
        schema_context: str,
    ) -> TranslatedGraphQuery:
        """Translate a natural language question into a parameterized Cypher query."""
