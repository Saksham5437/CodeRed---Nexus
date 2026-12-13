import re
from dataclasses import dataclass

from app.ai.prompts.entity_extraction import (
    ENTITY_EXTRACTION_SYSTEM_PROMPT,
    build_entity_extraction_prompt,
)
from app.ai.providers.base import LLMProvider
from app.ai.providers.llm_provider import extract_json_object
from app.ai.schemas.response import ExtractedEntityRef, QuestionIntent
from app.ai.utils.context_manager import BoundedContextState
from app.core.logging import get_logger
from app.graph.models import EntityType

logger = get_logger(__name__)

VALID_INTENTS: frozenset[str] = frozenset(
    {
        "impact_change",
        "dependencies_upstream",
        "dependents_downstream",
        "relationship_between",
        "compare_entities",
        "architecture_overview",
        "subgraph_summary",
        "entity_metadata",
    }
)

IDENT_PATTERN = re.compile(r"\b[A-Z][A-Z0-9_]{2,}(?:_[A-Z0-9]+)*\b")
QUOTED_PATTERN = re.compile(r"[`'\"]([A-Za-z0-9_.\- ]{2,64})[`'\"]")
PRONOUN_REF_PATTERN = re.compile(
    r"\b(it|its|this|that|the entity|that entity|that table|that service|that application|that module)\b",
    re.IGNORECASE,
)

STOPWORD_UPPER: frozenset[str] = frozenset(
    {
        "SQL",
        "API",
        "THE",
        "AND",
        "FOR",
        "WHAT",
        "WHICH",
        "HOW",
        "WHY",
        "WHEN",
        "WHERE",
        "IF",
        "IN",
        "ON",
        "TO",
        "OF",
        "IS",
        "ARE",
        "DB",
        "ID",
    }
)

TYPE_HINTS: dict[str, EntityType] = {
    "table": EntityType.TABLE,
    "field": EntityType.FIELD,
    "column": EntityType.FIELD,
    "program": EntityType.PROGRAM,
    "service": EntityType.SERVICE,
    "module": EntityType.MODULE,
    "application": EntityType.APPLICATION,
    "app": EntityType.APPLICATION,
    "database": EntityType.DATABASE,
    "rule": EntityType.BUSINESS_RULE,
    "api": EntityType.API,
    "endpoint": EntityType.API,
    "report": EntityType.REPORT,
    "function": EntityType.FUNCTION,
}


@dataclass(frozen=True)
class ExtractionResult:
    intent: QuestionIntent
    entities: list[ExtractedEntityRef]
    requested_depth: int | None = None


def normalize_entity_name(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.\- ]+", " ", raw).strip()
    cleaned = re.sub(r"\s+", "_", cleaned)
    return cleaned.upper()


def _heuristic_intent(question: str) -> QuestionIntent:
    q = question.lower()
    if any(k in q for k in ("compare", "difference between", "vs ", "versus")):
        return "compare_entities"
    if any(
        k in q
        for k in (
            "relationship between",
            "connection between",
            "connected to",
            "path between",
            "link between",
            "how is ",
            "relationship with",
        )
    ):
        return "relationship_between"
    if any(
        k in q
        for k in (
            "modify",
            "modified",
            "change",
            "changed",
            "update",
            "alter",
            "remove",
            "delete",
            "break",
            "what happens if",
            "what will happen",
            "impact of",
            "affect",
        )
    ):
        return "impact_change"
    if any(
        k in q
        for k in (
            "upstream",
            "depends on",
            "what does it read",
            "reads from",
            "sources of",
        )
    ):
        return "dependencies_upstream"
    if any(
        k in q
        for k in (
            "downstream",
            "what depends on",
            "who uses",
            "which programs use",
            "dependents",
            "consumers",
            "uses ",
        )
    ):
        return "dependents_downstream"
    if any(
        k in q
        for k in (
            "explain the architecture",
            "workspace overview",
            "how is this workspace",
            "system overview",
            "architecture of this",
        )
    ):
        return "architecture_overview"
    if any(k in q for k in ("summarize", "summary of", "overview of")):
        return "subgraph_summary"
    return "entity_metadata"


def _heuristic_entities(
    question: str, context: BoundedContextState
) -> list[ExtractedEntityRef]:
    refs: list[ExtractedEntityRef] = []
    seen: set[str] = set()

    for match in IDENT_PATTERN.finditer(question):
        token = match.group(0)
        if token in STOPWORD_UPPER or len(token) < 3:
            continue
        norm = normalize_entity_name(token)
        if norm not in seen:
            seen.add(norm)
            refs.append(
                ExtractedEntityRef(
                    raw_mention=token,
                    normalized_name=norm,
                    inferred_type=_infer_type_from_name(norm),
                )
            )

    for match in QUOTED_PATTERN.finditer(question):
        token = match.group(1).strip()
        norm = normalize_entity_name(token)
        if norm and norm not in STOPWORD_UPPER and norm not in seen:
            seen.add(norm)
            refs.append(
                ExtractedEntityRef(
                    raw_mention=token,
                    normalized_name=norm,
                    inferred_type=_infer_type_from_name(norm),
                )
            )

    # Check lowercase named phrases like "customer table", "order service", "payment module"
    lower_phrase = re.finditer(
        r"\b([a-z][a-z0-9_]+)\s+(table|field|column|service|module|application|database|program|report|rule|api|function)\b",
        question,
        re.IGNORECASE,
    )
    for m in lower_phrase:
        combined = f"{m.group(1)}_{m.group(2)}"
        norm = normalize_entity_name(combined)
        if norm not in seen:
            seen.add(norm)
            refs.append(
                ExtractedEntityRef(
                    raw_mention=m.group(0),
                    normalized_name=norm,
                    inferred_type=TYPE_HINTS.get(m.group(2).lower()),
                )
            )

    # Bounded follow-up context resolution (e.g. "What about its relationship with ORDER_SERVICE?")
    if PRONOUN_REF_PATTERN.search(question) and context.primary_entity:
        primary_name = str(context.primary_entity.get("name", ""))
        norm_primary = normalize_entity_name(primary_name)
        if norm_primary and norm_primary not in seen:
            seen.add(norm_primary)
            refs.insert(
                0,
                ExtractedEntityRef(
                    raw_mention=primary_name,
                    normalized_name=norm_primary,
                    inferred_type=_safe_entity_type(context.primary_entity.get("entity_type")),
                    from_context=True,
                ),
            )

    return refs


def _infer_type_from_name(name: str) -> EntityType | None:
    upper = name.upper()
    if upper.endswith("_TABLE") or upper.startswith("TBL_"):
        return EntityType.TABLE
    if upper.endswith("_ID") or upper.startswith("FLD_"):
        return EntityType.FIELD
    if upper.endswith("_SERVICE") or upper.startswith("SVC_"):
        return EntityType.SERVICE
    if upper.endswith("_MODULE") or upper.startswith("MOD_"):
        return EntityType.MODULE
    if upper.endswith("_APP") or upper.endswith("_APPLICATION"):
        return EntityType.APPLICATION
    if upper.endswith("_DB") or upper.endswith("_DATABASE"):
        return EntityType.DATABASE
    if upper.endswith("_PROGRAM") or upper.endswith("_BATCH"):
        return EntityType.PROGRAM
    if upper.endswith("_API"):
        return EntityType.API
    if upper.endswith("_REPORT"):
        return EntityType.REPORT
    if upper.endswith("_RULE"):
        return EntityType.BUSINESS_RULE
    return None


def _safe_entity_type(raw: object) -> EntityType | None:
    if not raw:
        return None
    try:
        return EntityType(str(raw).upper())
    except ValueError:
        return None


class EntityExtractor:
    """Extracts enterprise entity mentions and classifies intent safely."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider

    async def extract(
        self,
        *,
        question: str,
        context: BoundedContextState,
        use_llm: bool = True,
    ) -> ExtractionResult:
        heuristic_intent = _heuristic_intent(question)
        heuristic_refs = _heuristic_entities(question, context)

        if not use_llm or self._llm is None:
            return ExtractionResult(
                intent=heuristic_intent,
                entities=heuristic_refs,
            )

        try:
            prompt = build_entity_extraction_prompt(
                question=question,
                recent_entities=context.recent_entity_names,
            )
            llm_res = await self._llm.generate(
                ENTITY_EXTRACTION_SYSTEM_PROMPT,
                prompt,
                temperature=0.0,
                max_tokens=320,
                json_mode=True,
            )
            parsed = extract_json_object(llm_res.content)
            if not parsed:
                return ExtractionResult(intent=heuristic_intent, entities=heuristic_refs)

            raw_intent = str(parsed.get("intent") or "").strip()
            intent: QuestionIntent = (
                raw_intent  # type: ignore[assignment]
                if raw_intent in VALID_INTENTS
                else heuristic_intent
            )

            # Merge LLM-extracted entities with deterministic tokens (never drop explicit uppercase identifiers)
            merged: list[ExtractedEntityRef] = list(heuristic_refs)
            seen = {ref.normalized_name for ref in merged}
            for item in parsed.get("entities") or []:
                if not isinstance(item, dict):
                    continue
                raw_name = str(item.get("name") or "").strip()
                norm = normalize_entity_name(raw_name)
                if not norm or norm in STOPWORD_UPPER or norm in seen:
                    continue
                seen.add(norm)
                merged.append(
                    ExtractedEntityRef(
                        raw_mention=raw_name,
                        normalized_name=norm,
                        inferred_type=_safe_entity_type(item.get("inferred_type"))
                        or _infer_type_from_name(norm),
                    )
                )

            raw_depth = parsed.get("depth")
            depth = (
                max(1, min(5, int(raw_depth)))
                if isinstance(raw_depth, int)
                else None
            )
            return ExtractionResult(intent=intent, entities=merged, requested_depth=depth)
        except Exception as exc:
            logger.debug("LLM extraction fallback to deterministic parser: %s", exc)
            return ExtractionResult(intent=heuristic_intent, entities=heuristic_refs)
