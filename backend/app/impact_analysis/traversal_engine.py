from collections import deque

from app.graph.schemas import GraphEdgeOut, GraphNodeOut
from app.graph.traversal import is_downstream_step, is_upstream_step


class TraversalResult:
    def __init__(self) -> None:
        self.depth_by_node: dict[str, int] = {}
        self.parent_by_node: dict[str, tuple[str, GraphEdgeOut]] = {}
        self.edges: dict[str, GraphEdgeOut] = {}


def traverse(
    *, root_id: str, nodes: dict[str, GraphNodeOut], edges: list[GraphEdgeOut],
    direction: str, depth: int, entity_types: list[str] | None,
    relationship_types: list[str] | None, limit: int = 500,
) -> TraversalResult:
    result = TraversalResult()
    result.depth_by_node[root_id] = 0
    queue: deque[str] = deque([root_id])
    allowed_types = set(entity_types or [])
    allowed_relationships = set(relationship_types or [])
    while queue and len(result.depth_by_node) <= limit:
        current = queue.popleft()
        current_depth = result.depth_by_node[current]
        if current_depth >= depth:
            continue
        for edge in edges:
            if allowed_relationships and edge.relationship_type.value not in allowed_relationships:
                continue
            candidates: list[str] = []
            if direction in ("all", "upstream"):
                candidate = is_upstream_step(edge, current)
                if candidate:
                    candidates.append(candidate)
            if direction in ("all", "downstream"):
                candidate = is_downstream_step(edge, current)
                if candidate:
                    candidates.append(candidate)
            for candidate in candidates:
                node = nodes.get(candidate)
                if node is None or (allowed_types and node.entity_type.value not in allowed_types):
                    continue
                result.edges[edge.id] = edge
                if candidate not in result.depth_by_node:
                    result.depth_by_node[candidate] = current_depth + 1
                    result.parent_by_node[candidate] = (current, edge)
                    queue.append(candidate)
    return result

