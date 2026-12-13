from app.impact_analysis.schemas import ImpactClassification


def classify(depth: int, relationship_types: list[str], node_metadata: dict) -> ImpactClassification:
    if not relationship_types:
        return "UNKNOWN"
    if depth == 1:
        return "DIRECT"
    if depth == 2:
        return "INDIRECT"
    if depth > 2:
        return "TRANSITIVE"
    return "POTENTIAL" if node_metadata.get("criticality") is None else "UNKNOWN"

