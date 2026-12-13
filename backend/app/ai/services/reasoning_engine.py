from dataclasses import dataclass

from app.ai.prompts.answer_generation import (
    ANSWER_GENERATION_SYSTEM_PROMPT,
    build_answer_generation_prompt,
)
from app.ai.providers.base import LLMProvider
from app.ai.providers.llm_provider import extract_json_object
from app.ai.schemas.response import ConfidenceLevel, QuestionIntent, ResolvedEntityCandidate
from app.ai.services.query_planner import PlannedGraphRetrieval
from app.ai.utils.context_manager import BoundedContextState
from app.ai.utils.evidence_builder import format_evidence_for_llm


@dataclass(frozen=True)
class ReasonedDraft:
    direct_answer: str
    relationship_explanation: str
    confirmed_facts: list[str]
    potential_impacts: list[str]
    limitations: list[str]
    confidence_level: ConfidenceLevel
    confidence_explanation: str
    next_actions: list[str]


class ReasoningEngine:
    """Synthesizes graph-grounded explanations from validated Neo4j evidence using the LLM provider."""

    def __init__(self, llm_provider: LLMProvider) -> None:
        self._llm = llm_provider

    async def reason(
        self,
        *,
        question: str,
        intent: QuestionIntent,
        resolved_entities: list[ResolvedEntityCandidate],
        retrieval: PlannedGraphRetrieval,
        context: BoundedContextState,
    ) -> ReasonedDraft:
        evidence_text = format_evidence_for_llm(
            identified_entities=resolved_entities,
            nodes=retrieval.nodes,
            evidence=retrieval.evidence,
            paths=retrieval.paths,
        )
        user_prompt = build_answer_generation_prompt(
            question=question,
            intent=intent,
            evidence_context=evidence_text,
            recent_turns_summary=context.recent_turns_summary,
        )

        llm_res = await self._llm.generate(
            ANSWER_GENERATION_SYSTEM_PROMPT,
            user_prompt,
            temperature=0.0,
            max_tokens=1100,
            json_mode=True,
        )

        parsed = extract_json_object(llm_res.content)
        valid_names = {n.name.upper() for n in retrieval.nodes} | {
            e.name.upper() for e in resolved_entities
        }

        if not parsed:
            # Structured fallback grounded strictly in confirmed retrieved facts
            facts = [
                f"{ev.source_name} ({ev.source_type.value}) -[{ev.relationship_type}]-> {ev.target_name} ({ev.target_type.value})"
                for ev in retrieval.evidence[:12]
            ]
            return ReasonedDraft(
                direct_answer=llm_res.content.strip()[:1200],
                relationship_explanation=(
                    f"Retrieved {len(retrieval.nodes)} entities and {len(retrieval.evidence)} relationships from Neo4j."
                ),
                confirmed_facts=facts,
                potential_impacts=[],
                limitations=[
                    "LLM returned unstructured output; confirmed graph facts below come directly from Neo4j records.",
                    f"Traversal depth bounded at {retrieval.plan.depth} hop(s).",
                ],
                confidence_level="medium" if retrieval.evidence else "low",
                confidence_explanation="Answer grounded in retrieved Neo4j records.",
                next_actions=["Open the retrieved subgraph in Knowledge Explorer to inspect individual edges."],
            )

        direct_answer = str(parsed.get("direct_answer") or "").strip()
        if not direct_answer:
            direct_answer = (
                f"Retrieved {len(retrieval.nodes)} connected entities and {len(retrieval.evidence)} verified relationships."
            )

        rel_explanation = str(parsed.get("relationship_explanation") or "").strip()
        confirmed = self._clean_string_list(parsed.get("confirmed_facts"))
        impacts = self._clean_string_list(parsed.get("potential_impacts"))
        limitations = self._clean_string_list(parsed.get("limitations"))
        next_actions = self._clean_string_list(parsed.get("next_actions"))

        # Ensure confirmed facts are anchored in actual Neo4j entities if evidence exists
        if retrieval.evidence and not confirmed:
            confirmed = [
                f"{ev.source_name} -[{ev.relationship_type}]-> {ev.target_name}"
                for ev in retrieval.evidence[:10]
            ]
        elif confirmed and valid_names:
            # Verify each confirmed fact mentions at least one retrieved entity name when nodes exist
            verified_facts = [
                fact
                for fact in confirmed
                if any(name in fact.upper() for name in valid_names)
            ]
            if verified_facts:
                confirmed = verified_facts

        if not limitations:
            limitations = [
                f"Analysis covers a bounded subgraph (up to depth {retrieval.plan.depth}, {len(retrieval.nodes)} of {retrieval.total_workspace_nodes} workspace entities).",
            ]
            if not retrieval.evidence:
                limitations.append("No connected relationships were found for this scope in Neo4j.")

        raw_conf = str(parsed.get("confidence_level") or "").strip().lower()
        conf_level: ConfidenceLevel = (
            raw_conf  # type: ignore[assignment]
            if raw_conf in ("high", "medium", "low")
            else ("high" if retrieval.evidence else "low")
        )
        conf_expl = str(parsed.get("confidence_explanation") or "").strip() or (
            f"Derived from {len(retrieval.evidence)} confirmed Neo4j relationship(s)."
        )

        return ReasonedDraft(
            direct_answer=direct_answer,
            relationship_explanation=rel_explanation,
            confirmed_facts=confirmed,
            potential_impacts=impacts,
            limitations=limitations,
            confidence_level=conf_level,
            confidence_explanation=conf_expl,
            next_actions=next_actions,
        )

    @staticmethod
    def _clean_string_list(raw: object) -> list[str]:
        if not isinstance(raw, list):
            return []
        return [str(item).strip() for item in raw if str(item).strip()][:12]
