from typing import Any

from app.ai.schemas.response import ResolvedEntityCandidate
from app.models.assistant import AIConversation

MAX_RECENT_TURNS = 4
MAX_RECENT_ENTITIES = 6


class BoundedContextState:
    """Bounded conversational memory scoped strictly to one user/workspace conversation."""

    def __init__(
        self,
        *,
        recent_entities: list[dict[str, Any]],
        last_intent: str | None,
        recent_turns_summary: str,
    ) -> None:
        self.recent_entities = recent_entities
        self.last_intent = last_intent
        self.recent_turns_summary = recent_turns_summary

    @property
    def recent_entity_names(self) -> list[str]:
        return [str(item.get("name", "")) for item in self.recent_entities if item.get("name")]

    @property
    def primary_entity(self) -> dict[str, Any] | None:
        return self.recent_entities[0] if self.recent_entities else None


def load_bounded_context(conversation: AIConversation | None) -> BoundedContextState:
    """Extract only bounded entities and the last N turns instead of flooding prompts."""
    if conversation is None:
        return BoundedContextState(
            recent_entities=[],
            last_intent=None,
            recent_turns_summary="No prior conversation turns.",
        )

    summary = conversation.context_summary or {}
    recent_entities = list(summary.get("recent_entities") or [])[:MAX_RECENT_ENTITIES]
    last_intent = summary.get("last_intent")

    messages = list(conversation.messages or [])
    recent_slice = messages[-(MAX_RECENT_TURNS * 2) :]
    if not recent_slice:
        turns_text = "No prior turns in this conversation."
    else:
        lines: list[str] = []
        for msg in recent_slice:
            prefix = "User" if msg.role == "user" else "Assistant"
            snippet = msg.content.replace("\n", " ").strip()[:220]
            lines.append(f"- {prefix}: {snippet}")
        turns_text = "\n".join(lines)

    return BoundedContextState(
        recent_entities=recent_entities,
        last_intent=str(last_intent) if last_intent else None,
        recent_turns_summary=turns_text,
    )


def build_next_context_summary(
    *,
    previous: dict[str, Any] | None,
    identified_entities: list[ResolvedEntityCandidate],
    intent: str,
) -> dict[str, Any]:
    """Maintain rolling bounded entity memory for contextual follow-up resolution."""
    prev_entities = list((previous or {}).get("recent_entities") or [])
    merged: list[dict[str, Any]] = [
        {
            "id": entity.id,
            "name": entity.name,
            "entity_type": entity.entity_type.value,
        }
        for entity in identified_entities
    ]
    seen_ids = {item["id"] for item in merged}
    for old in prev_entities:
        old_id = str(old.get("id", ""))
        if old_id and old_id not in seen_ids:
            merged.append(old)
            seen_ids.add(old_id)
        if len(merged) >= MAX_RECENT_ENTITIES:
            break

    return {
        "recent_entities": merged[:MAX_RECENT_ENTITIES],
        "last_intent": intent,
    }
