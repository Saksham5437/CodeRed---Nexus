from app.graph.models import EntityType, RelationshipType
from app.graph.schemas import GraphEdgeOut, GraphNodeOut
from app.impact_analysis.impact_classifier import classify
from app.impact_analysis.risk_engine import assess
from app.impact_analysis.traversal_engine import traverse


def node(node_id: str, name: str) -> GraphNodeOut:
    return GraphNodeOut(id=node_id, name=name, entity_type=EntityType.TABLE, workspace_id="ws", abstraction_level=5)


def edge(edge_id: str, source: str, target: str, relationship: RelationshipType) -> GraphEdgeOut:
    return GraphEdgeOut(id=edge_id, source=source, target=target, relationship_type=relationship, workspace_id="ws")


def test_traversal_preserves_semantic_direction_and_prevents_duplicates() -> None:
    nodes = {key: node(key, key) for key in ("root", "upstream", "downstream")}
    edges = [edge("pull", "root", "upstream", RelationshipType.READS_FROM), edge("push", "root", "downstream", RelationshipType.WRITES_TO)]
    result = traverse(root_id="root", nodes=nodes, edges=edges, direction="upstream", depth=3, entity_types=None, relationship_types=None)
    assert set(result.depth_by_node) == {"root", "upstream"}
    assert result.depth_by_node["upstream"] == 1


def test_classification_is_depth_based_and_explainable() -> None:
    assert classify(1, ["READS_FROM"], {}) == "DIRECT"
    assert classify(2, ["CALLS", "USES"], {}) == "INDIRECT"
    assert classify(3, ["CALLS", "USES", "CONTAINS"], {}) == "TRANSITIVE"


def test_risk_marks_missing_criticality_metadata_incomplete() -> None:
    result = assess(affected=[(node("a", "A"), 1, ["READS_FROM"])], paths=1)
    assert result.status == "incomplete"
    assert result.category == "LOW"
    assert result.missing_information

