from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class GraphExplanation:
    summary: str
    cited_node_ids: list[str]
    cited_relationships: list[str]


class GraphExplainerService(ABC):
    """Contract for producing graph-grounded AI explanations."""

    @abstractmethod
    async def explain(
        self,
        question: str,
        graph_records: list[dict[str, Any]],
    ) -> GraphExplanation:
        """Generate a factual explanation strictly grounded in retrieved graph records."""
