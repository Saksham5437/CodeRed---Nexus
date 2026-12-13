from app.ai.schemas.response import (
    ConfidenceAssessment,
    QuestionIntent,
    ResolvedEntityCandidate,
    StructuredAIResponse,
    SuggestedAction,
)
from app.ai.services.entity_resolver import EntityResolutionOutcome
from app.ai.services.query_planner import PlannedGraphRetrieval
from app.ai.services.reasoning_engine import ReasonedDraft


class ResponseFormatter:
    """Assembles Pydantic-validated structured AI responses with verified Explorer navigation actions."""

    @staticmethod
    def format_clarification(
        *,
        intent: QuestionIntent,
        resolution: EntityResolutionOutcome,
    ) -> StructuredAIResponse:
        names = ", ".join(c.name for c in resolution.clarification_candidates[:5])
        return StructuredAIResponse(
            status="clarification_required",
            intent=intent,
            answer=(
                f"Multiple entities in this workspace match your query ({names}). "
                "Select the specific entity below to continue analysis."
            ),
            identified_entities=resolution.resolved,
            clarification_candidates=resolution.clarification_candidates,
            confidence=ConfidenceAssessment(
                level="low",
                explanation="Ambiguous entity match requires user confirmation before traversing Neo4j.",
            ),
            limitations=["Did not execute dependency traversal automatically because multiple candidates matched."],
        )

    @staticmethod
    def format_not_found(
        *,
        intent: QuestionIntent,
        resolution: EntityResolutionOutcome,
    ) -> StructuredAIResponse:
        missing = ", ".join(resolution.unresolved_mentions) or "the requested entity"
        if resolution.workspace_node_count == 0:
            answer = (
                "This workspace currently has zero entities ingested in Neo4j, "
                f"so '{missing}' cannot be resolved against an active knowledge graph."
            )
            limitations = ["No entities exist in Neo4j for this workspace yet."]
        else:
            answer = (
                f"Could not find '{missing}' among the {resolution.workspace_node_count} "
                "entities currently indexed in this workspace's knowledge graph."
            )
            limitations = [
                f"Unresolved entity reference(s): {missing}.",
                "Verify exact naming in Graph Search or Knowledge Explorer.",
            ]

        return StructuredAIResponse(
            status="not_found",
            intent=intent,
            answer=answer,
            confidence=ConfidenceAssessment(
                level="high",
                explanation="Verified directly against workspace-scoped Neo4j entities.",
            ),
            limitations=limitations,
            suggested_actions=[
                SuggestedAction(
                    label="Open Knowledge Explorer",
                    action_type="open_explorer",
                )
            ],
        )

    @staticmethod
    def format_answered(
        *,
        intent: QuestionIntent,
        resolved_entities: list[ResolvedEntityCandidate],
        retrieval: PlannedGraphRetrieval,
        draft: ReasonedDraft,
    ) -> StructuredAIResponse:
        status = (
            "insufficient_data"
            if retrieval.total_workspace_nodes == 0
            or (resolved_entities and not retrieval.evidence and intent != "entity_metadata")
            else "answered"
        )

        actions: list[SuggestedAction] = []
        primary = resolved_entities[0] if resolved_entities else None
        node_ids = [n.id for n in retrieval.nodes[:30]]
        edge_ids = [e.id for e in retrieval.edges[:40]]

        if primary is not None:
            actions.append(
                SuggestedAction(
                    label=f"Open {primary.name} in Explorer",
                    action_type="open_explorer",
                    node_id=primary.id,
                    direction="all",
                    depth=retrieval.plan.depth,
                    highlight_node_ids=node_ids,
                    highlight_edge_ids=edge_ids,
                )
            )
            actions.append(
                SuggestedAction(
                    label=f"Explore Upstream ({primary.name})",
                    action_type="explore_upstream",
                    node_id=primary.id,
                    direction="upstream",
                    depth=retrieval.plan.depth,
                    highlight_node_ids=node_ids,
                    highlight_edge_ids=edge_ids,
                )
            )
            actions.append(
                SuggestedAction(
                    label=f"Explore Downstream ({primary.name})",
                    action_type="explore_downstream",
                    node_id=primary.id,
                    direction="downstream",
                    depth=retrieval.plan.depth,
                    highlight_node_ids=node_ids,
                    highlight_edge_ids=edge_ids,
                )
            )
        elif retrieval.nodes:
            actions.append(
                SuggestedAction(
                    label="Open Workspace Graph in Explorer",
                    action_type="open_explorer",
                    node_id=retrieval.nodes[0].id,
                    direction="all",
                    depth=2,
                    highlight_node_ids=node_ids,
                    highlight_edge_ids=edge_ids,
                )
            )

        for follow_up in draft.next_actions[:2]:
            actions.append(
                SuggestedAction(
                    label=follow_up[:72],
                    action_type="follow_up_query",
                    follow_up_question=follow_up,
                )
            )

        return StructuredAIResponse(
            status=status,
            intent=intent,
            answer=draft.direct_answer,
            identified_entities=resolved_entities,
            relationships=retrieval.edges,
            paths=retrieval.paths,
            confirmed_facts=draft.confirmed_facts,
            potential_impacts=draft.potential_impacts,
            relationship_explanation=draft.relationship_explanation,
            evidence=retrieval.evidence,
            confidence=ConfidenceAssessment(
                level=draft.confidence_level,
                explanation=draft.confidence_explanation,
            ),
            limitations=draft.limitations,
            suggested_actions=actions,
            cypher_audit=retrieval.plan.cypher_audit,
        )
