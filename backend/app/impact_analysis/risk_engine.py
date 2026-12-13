from app.graph.schemas import GraphNodeOut
from app.impact_analysis.schemas import RiskAssessment


def assess(*, affected: list[tuple[GraphNodeOut, int, list[str]]], paths: int) -> RiskAssessment:
    factors: list[str] = []
    evidence: list[str] = []
    missing: list[str] = []
    applications = {node.id for node, _, _ in affected if node.entity_type.value == "APPLICATION"}
    known_critical = [node for node, _, _ in affected if node.metadata.get("criticality")]
    max_depth = max((depth for _, depth, _ in affected), default=0)
    if max_depth >= 3:
        factors.append(f"Dependency propagation reaches depth {max_depth}.")
    if len(affected) >= 10:
        factors.append(f"{len(affected)} affected components were discovered.")
    if applications:
        factors.append(f"{len(applications)} application-level component(s) are involved.")
    if paths:
        evidence.append(f"{paths} graph-backed dependency path(s) were reconstructed.")
    if known_critical:
        factors.append(f"{len(known_critical)} affected component(s) expose criticality metadata.")
    else:
        missing.append("Criticality metadata is not present on affected graph entities.")
    if not affected:
        category = "UNDETERMINED"
        missing.append("No graph relationships were discovered for the selected scope.")
    elif max_depth >= 3 or len(affected) >= 10:
        category = "HIGH"
    elif len(affected) >= 4 or applications:
        category = "MEDIUM"
    else:
        category = "LOW"
    if missing:
        status = "incomplete"
    else:
        status = "complete"
    actions = ["Review each confirmed dependency path before approving the change."]
    if missing:
        actions.append("Enrich graph criticality and business-importance metadata.")
    return RiskAssessment(status=status, category=category, factors=factors, evidence=evidence,
                          missing_information=missing, recommended_actions=actions)

