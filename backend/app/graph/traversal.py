from collections import deque

from app.graph.models import RelationshipType
from app.graph.schemas import GraphEdgeOut, GraphNodeOut, TraversalDirection

# Relationship semantics:
# - Dependency / pull edges: (A)-[r]->(B) means B influences A (B is upstream of A; A is downstream of B).
# - Push / structural edges: (A)-[r]->(B) means A feeds/owns B (A is upstream of B; B is downstream of A).
PULL_DEPENDENCY_TYPES: frozenset[str] = frozenset(
    {
        RelationshipType.CALLS.value,
        RelationshipType.DEPENDS_ON.value,
        RelationshipType.USES.value,
        RelationshipType.REFERENCES.value,
        RelationshipType.IMPLEMENTS.value,
        RelationshipType.READS_FROM.value,
        RelationshipType.DERIVES_FROM.value,
    }
)

PUSH_FLOW_TYPES: frozenset[str] = frozenset(
    {
        RelationshipType.WRITES_TO.value,
        RelationshipType.TRIGGERS.value,
        RelationshipType.EXPOSES.value,
        RelationshipType.CONTAINS.value,
    }
)


def is_upstream_step(edge: GraphEdgeOut, current_node_id: str) -> str | None:
    """Return neighbor node ID if the edge moves semantically upstream from current_node_id."""
    if edge.source == current_node_id and edge.relationship_type.value in PULL_DEPENDENCY_TYPES:
        return edge.target
    if edge.target == current_node_id and edge.relationship_type.value in PUSH_FLOW_TYPES:
        return edge.source
    return None


def is_downstream_step(edge: GraphEdgeOut, current_node_id: str) -> str | None:
    """Return neighbor node ID if the edge moves semantically downstream from current_node_id."""
    if edge.target == current_node_id and edge.relationship_type.value in PULL_DEPENDENCY_TYPES:
        return edge.source
    if edge.source == current_node_id and edge.relationship_type.value in PUSH_FLOW_TYPES:
        return edge.target
    return None


def traverse_subgraph(
    *,
    root_node_id: str,
    nodes_by_id: dict[str, GraphNodeOut],
    edges: list[GraphEdgeOut],
    direction: TraversalDirection,
    depth: int,
    limit: int,
) -> tuple[list[GraphNodeOut], list[GraphEdgeOut]]:
    """Bounded BFS traversal honoring semantic direction and preventing loops/duplicates."""
    if root_node_id not in nodes_by_id:
        return [], []

    visited_nodes: set[str] = {root_node_id}
    collected_edges: dict[str, GraphEdgeOut] = {}
    queue: deque[tuple[str, int]] = deque([(root_node_id, 0)])

    while queue and len(visited_nodes) < limit:
        current_id, current_depth = queue.popleft()
        if current_depth >= depth:
            continue

        for edge in edges:
            candidates: list[str] = []
            if direction in ("all", "upstream"):
                up_id = is_upstream_step(edge, current_id)
                if up_id:
                    candidates.append(up_id)
            if direction in ("all", "downstream"):
                down_id = is_downstream_step(edge, current_id)
                if down_id:
                    candidates.append(down_id)

            for next_id in candidates:
                if next_id not in nodes_by_id:
                    continue
                collected_edges[edge.id] = edge
                if next_id not in visited_nodes and len(visited_nodes) < limit:
                    visited_nodes.add(next_id)
                    queue.append((next_id, current_depth + 1))

    # Also include edges whose both endpoints are already in visited_nodes
    for edge in edges:
        if edge.source in visited_nodes and edge.target in visited_nodes:
            collected_edges[edge.id] = edge

    ordered_nodes = [nodes_by_id[nid] for nid in visited_nodes if nid in nodes_by_id]
    return ordered_nodes, list(collected_edges.values())
