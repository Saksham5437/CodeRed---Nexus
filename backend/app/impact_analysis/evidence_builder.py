from app.graph.schemas import GraphNodeOut


def evidence_for(node: GraphNodeOut, relationship_types: list[str], depth: int) -> list[str]:
    return [
        f"Reached at dependency depth {depth} from the selected entity.",
        f"Relationship semantics: {', '.join(relationship_types)}.",
        f"Graph entity {node.id} belongs to workspace {node.workspace_id}.",
    ]

