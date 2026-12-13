from dataclasses import dataclass

from app.ai.schemas.response import ExtractedEntityRef, ResolvedEntityCandidate
from app.graph.repository import GraphRepository
from app.graph.schemas import GraphNodeOut


@dataclass(frozen=True)
class EntityResolutionOutcome:
    resolved: list[ResolvedEntityCandidate]
    ambiguous: bool
    clarification_candidates: list[ResolvedEntityCandidate]
    unresolved_mentions: list[str]
    workspace_node_count: int


def _score_candidate(mention: ExtractedEntityRef, node: GraphNodeOut) -> tuple[float, str] | None:
    norm_mention = mention.normalized_name
    norm_node_name = node.name.strip().upper().replace(" ", "_")
    norm_node_id = node.id.strip().upper()

    score = 0.0
    reason = ""

    if norm_node_name == norm_mention or norm_node_id == norm_mention:
        score = 1.0
        reason = "exact_name_match"
    elif norm_node_name.startswith(norm_mention) or norm_mention in norm_node_name:
        ratio = len(norm_mention) / max(len(norm_node_name), 1)
        score = round(min(0.92, 0.65 + ratio * 0.25), 3)
        reason = "partial_name_match"
    else:
        # Compare token overlap (e.g., CUSTOMER_VALIDATION vs CUSTOMER_VALIDATOR)
        m_tokens = {t for t in norm_mention.split("_") if len(t) >= 3}
        n_tokens = {t for t in norm_node_name.split("_") if len(t) >= 3}
        overlap = m_tokens & n_tokens
        if overlap:
            jaccard = len(overlap) / max(len(m_tokens | n_tokens), 1)
            if jaccard >= 0.4:
                score = round(min(0.78, 0.45 + jaccard * 0.35), 3)
                reason = "token_overlap_match"

    if score <= 0.0:
        return None

    if mention.inferred_type and node.entity_type == mention.inferred_type and score < 1.0:
        score = round(min(0.97, score + 0.08), 3)
        reason = f"{reason}+type_match"

    return score, reason


def _to_candidate(node: GraphNodeOut, score: float, reason: str) -> ResolvedEntityCandidate:
    return ResolvedEntityCandidate(
        id=node.id,
        name=node.name,
        entity_type=node.entity_type,
        abstraction_level=node.abstraction_level,
        description=node.description,
        application=node.application,
        module=node.module,
        database_name=node.database_name,
        score=score,
        match_reason=reason,
    )


class EntityResolver:
    """Resolves extracted natural-language entity references strictly within workspace Neo4j scope."""

    def __init__(self, graph_repo: GraphRepository) -> None:
        self._graph_repo = graph_repo

    async def resolve(
        self,
        *,
        workspace_id: str,
        mentions: list[ExtractedEntityRef],
        selected_entity_id: str | None = None,
    ) -> EntityResolutionOutcome:
        nodes_map, _ = await self._graph_repo.get_workspace_snapshot(
            workspace_id=workspace_id, node_limit=500
        )
        all_nodes = list(nodes_map.values())
        workspace_count = len(all_nodes)

        # If user explicitly picked a disambiguated entity ID, bind directly
        if selected_entity_id and selected_entity_id in nodes_map:
            chosen = nodes_map[selected_entity_id]
            resolved_list = [_to_candidate(chosen, 1.0, "user_selected")]
            # Also try resolving any secondary mention (e.g. "relationship with ORDER_SERVICE")
            for mention in mentions:
                sec = self._match_single(mention, all_nodes)
                if sec and len(sec) == 1 and sec[0].id != chosen.id:
                    resolved_list.append(sec[0])
            return EntityResolutionOutcome(
                resolved=resolved_list,
                ambiguous=False,
                clarification_candidates=[],
                unresolved_mentions=[],
                workspace_node_count=workspace_count,
            )

        if not mentions or not all_nodes:
            return EntityResolutionOutcome(
                resolved=[],
                ambiguous=False,
                clarification_candidates=[],
                unresolved_mentions=[m.raw_mention for m in mentions],
                workspace_node_count=workspace_count,
            )

        resolved: list[ResolvedEntityCandidate] = []
        seen_ids: set[str] = set()
        unresolved: list[str] = []

        for mention in mentions:
            candidates = self._match_single(mention, all_nodes)
            if not candidates:
                unresolved.append(mention.raw_mention)
                continue

            top = candidates[0]
            # Exact 1.0 single match or strong unambiguous winner (> 0.14 lead)
            if len(candidates) == 1 or (
                top.score >= 0.99 and candidates[1].score < 0.99
            ) or (top.score - candidates[1].score >= 0.15):
                if top.id not in seen_ids:
                    seen_ids.add(top.id)
                    resolved.append(top)
                continue

            # Ambiguous match: multiple entities have nearly identical confidence
            return EntityResolutionOutcome(
                resolved=resolved,
                ambiguous=True,
                clarification_candidates=candidates[:6],
                unresolved_mentions=unresolved,
                workspace_node_count=workspace_count,
            )

        return EntityResolutionOutcome(
            resolved=resolved,
            ambiguous=False,
            clarification_candidates=[],
            unresolved_mentions=unresolved,
            workspace_node_count=workspace_count,
        )

    @staticmethod
    def _match_single(
        mention: ExtractedEntityRef, all_nodes: list[GraphNodeOut]
    ) -> list[ResolvedEntityCandidate]:
        scored: list[ResolvedEntityCandidate] = []
        for node in all_nodes:
            result = _score_candidate(mention, node)
            if result is not None:
                score, reason = result
                scored.append(_to_candidate(node, score, reason))
        scored.sort(key=lambda item: (-item.score, item.abstraction_level, item.name))
        return scored
