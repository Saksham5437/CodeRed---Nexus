from dataclasses import dataclass

from app.ai.schemas.response import (
    EvidenceItem,
    GraphPathItem,
    QuestionIntent,
    ResolvedEntityCandidate,
)
from app.ai.services.cypher_validator import CypherValidator, ValidatedQueryPlan
from app.ai.utils.evidence_builder import build_evidence_items, build_graph_paths
from app.graph.repository import GraphRepository
from app.graph.schemas import GraphEdgeOut, GraphNodeOut
from app.graph.traversal import traverse_subgraph


@dataclass(frozen=True)
class PlannedGraphRetrieval:
    plan: ValidatedQueryPlan
    nodes: list[GraphNodeOut]
    edges: list[GraphEdgeOut]
    evidence: list[EvidenceItem]
    paths: list[GraphPathItem]
    total_workspace_nodes: int
    total_workspace_edges: int


class QueryPlanner:
    """Translates classified intents & resolved entities into validated read-only graph retrievals."""

    def __init__(
        self,
        graph_repo: GraphRepository,
        validator: CypherValidator | None = None,
    ) -> None:
        self._graph_repo = graph_repo
        self._validator = validator or CypherValidator()

    async def execute(
        self,
        *,
        workspace_id: str,
        intent: QuestionIntent,
        resolved_entities: list[ResolvedEntityCandidate],
        depth: int,
    ) -> PlannedGraphRetrieval:
        nodes_map, all_edges = await self._graph_repo.get_workspace_snapshot(
            workspace_id=workspace_id, node_limit=500
        )
        total_nodes = len(nodes_map)
        total_edges = len(all_edges)

        template_name = self._choose_template(intent, resolved_entities)
        entity_ids = [e.id for e in resolved_entities]

        plan = self._validator.validate_plan(
            template_name=template_name,
            workspace_id=workspace_id,
            depth=depth,
            limit=80,
            entity_ids=entity_ids,
        )

        if not resolved_entities:
            # Workspace / architecture overview slice
            overview_nodes, overview_edges = await self._graph_repo.get_overview_subgraph(
                workspace_id=workspace_id,
                entity_types=None,
                limit=min(plan.limit, 60),
            )
            slice_map = {n.id: n for n in overview_nodes}
            root_ids = [n.id for n in overview_nodes[:2]]
            evidence = build_evidence_items(
                nodes_by_id=slice_map, edges=overview_edges, root_ids=root_ids
            )
            paths = (
                build_graph_paths(
                    nodes_by_id=slice_map,
                    edges=overview_edges,
                    root_id=root_ids[0],
                    max_paths=6,
                    max_depth=3,
                )
                if root_ids
                else []
            )
            return PlannedGraphRetrieval(
                plan=plan,
                nodes=overview_nodes,
                edges=overview_edges,
                evidence=evidence,
                paths=paths,
                total_workspace_nodes=total_nodes,
                total_workspace_edges=total_edges,
            )

        primary = resolved_entities[0]
        secondary = resolved_entities[1] if len(resolved_entities) > 1 else None

        if template_name == "shortest_path_between" and secondary is not None:
            # Find bounded path between entity A & B; supplement with direct neighbors if disconnected
            direct_paths = build_graph_paths(
                nodes_by_id=nodes_map,
                edges=all_edges,
                root_id=primary.id,
                target_id=secondary.id,
                max_paths=6,
                max_depth=5,
            )
            collected_node_ids = {primary.id, secondary.id}
            collected_edge_ids: set[str] = set()
            for p in direct_paths:
                collected_node_ids.update(p.node_ids)
                collected_edge_ids.update(p.edge_ids)
            if not direct_paths:
                n_a, e_a = traverse_subgraph(
                    root_node_id=primary.id,
                    nodes_by_id=nodes_map,
                    edges=all_edges,
                    direction="all",
                    depth=1,
                    limit=30,
                )
                n_b, e_b = traverse_subgraph(
                    root_node_id=secondary.id,
                    nodes_by_id=nodes_map,
                    edges=all_edges,
                    direction="all",
                    depth=1,
                    limit=30,
                )
                for n in [*n_a, *n_b]:
                    collected_node_ids.add(n.id)
                for e in [*e_a, *e_b]:
                    collected_edge_ids.add(e.id)
            sub_nodes = [nodes_map[nid] for nid in collected_node_ids if nid in nodes_map]
            sub_edges = [e for e in all_edges if e.id in collected_edge_ids]
            sub_map = {n.id: n for n in sub_nodes}
            evidence = build_evidence_items(
                nodes_by_id=sub_map,
                edges=sub_edges,
                root_ids=[primary.id, secondary.id],
            )
            return PlannedGraphRetrieval(
                plan=plan,
                nodes=sub_nodes,
                edges=sub_edges,
                evidence=evidence,
                paths=direct_paths,
                total_workspace_nodes=total_nodes,
                total_workspace_edges=total_edges,
            )

        if template_name == "compare_neighborhoods" and secondary is not None:
            n_a, e_a = traverse_subgraph(
                root_node_id=primary.id,
                nodes_by_id=nodes_map,
                edges=all_edges,
                direction="all",
                depth=min(plan.depth, 2),
                limit=40,
            )
            n_b, e_b = traverse_subgraph(
                root_node_id=secondary.id,
                nodes_by_id=nodes_map,
                edges=all_edges,
                direction="all",
                depth=min(plan.depth, 2),
                limit=40,
            )
            merged_nodes = {n.id: n for n in [*n_a, *n_b]}
            merged_edges = {e.id: e for e in [*e_a, *e_b]}
            node_list = list(merged_nodes.values())
            edge_list = list(merged_edges.values())
            evidence = build_evidence_items(
                nodes_by_id=merged_nodes,
                edges=edge_list,
                root_ids=[primary.id, secondary.id],
            )
            paths = build_graph_paths(
                nodes_by_id=merged_nodes,
                edges=edge_list,
                root_id=primary.id,
                target_id=secondary.id,
                max_paths=4,
                max_depth=4,
            )
            return PlannedGraphRetrieval(
                plan=plan,
                nodes=node_list,
                edges=edge_list,
                evidence=evidence,
                paths=paths,
                total_workspace_nodes=total_nodes,
                total_workspace_edges=total_edges,
            )

        direction = (
            "upstream"
            if template_name == "traverse_upstream"
            else ("downstream" if template_name == "traverse_downstream" else "all")
        )
        eff_depth = 1 if template_name == "entity_detail" else plan.depth
        sub_nodes, sub_edges = traverse_subgraph(
            root_node_id=primary.id,
            nodes_by_id=nodes_map,
            edges=all_edges,
            direction=direction,
            depth=eff_depth,
            limit=plan.limit,
        )
        sub_map = {n.id: n for n in sub_nodes}
        evidence = build_evidence_items(
            nodes_by_id=sub_map,
            edges=sub_edges,
            root_ids=[primary.id],
        )
        paths = build_graph_paths(
            nodes_by_id=sub_map,
            edges=sub_edges,
            root_id=primary.id,
            max_paths=8,
            max_depth=min(eff_depth, 4),
        )
        return PlannedGraphRetrieval(
            plan=plan,
            nodes=sub_nodes,
            edges=sub_edges,
            evidence=evidence,
            paths=paths,
            total_workspace_nodes=total_nodes,
            total_workspace_edges=total_edges,
        )

    @staticmethod
    def _choose_template(
        intent: QuestionIntent,
        resolved_entities: list[ResolvedEntityCandidate],
    ) -> str:
        if not resolved_entities:
            return "workspace_overview"
        if intent == "relationship_between" and len(resolved_entities) >= 2:
            return "shortest_path_between"
        if intent == "compare_entities" and len(resolved_entities) >= 2:
            return "compare_neighborhoods"
        if intent == "dependencies_upstream":
            return "traverse_upstream"
        if intent == "dependents_downstream":
            return "traverse_downstream"
        if intent == "entity_metadata":
            return "entity_detail"
        return "bidirectional_impact"
