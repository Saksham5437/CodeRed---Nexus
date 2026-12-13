from app.impact_analysis.schemas import ImpactPath
from app.impact_analysis.traversal_engine import TraversalResult
from app.graph.schemas import GraphNodeOut


def build_paths(root_id: str, result: TraversalResult, nodes: dict[str, GraphNodeOut]) -> list[ImpactPath]:
    paths: list[ImpactPath] = []
    for target_id, target_depth in sorted(result.depth_by_node.items(), key=lambda item: (item[1], item[0])):
        if target_id == root_id:
            continue
        node_ids = [target_id]
        relationship_types: list[str] = []
        current = target_id
        while current != root_id and current in result.parent_by_node:
            parent, edge = result.parent_by_node[current]
            relationship_types.append(edge.relationship_type.value)
            node_ids.append(parent)
            current = parent
        node_ids.reverse()
        relationship_types.reverse()
        if current == root_id:
            names = [nodes[item].name for item in node_ids if item in nodes]
            paths.append(ImpactPath(
                source_id=root_id, target_id=target_id, node_ids=node_ids,
                relationship_types=relationship_types, length=target_depth,
                evidence=[" -> ".join(names), *relationship_types],
            ))
    return paths

