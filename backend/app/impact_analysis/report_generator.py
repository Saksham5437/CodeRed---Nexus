from datetime import datetime, timezone

from app.impact_analysis.schemas import ImpactAnalysisResponse, ImpactSummary


def generate(**kwargs: object) -> ImpactAnalysisResponse:
    components = kwargs["affected_components"]
    summary = ImpactSummary(
        total_affected=len(components),
        direct=sum(item.classification == "DIRECT" for item in components),
        indirect=sum(item.classification == "INDIRECT" for item in components),
        transitive=sum(item.classification == "TRANSITIVE" for item in components),
        applications_involved=len({item.node.id for item in components if item.node.entity_type.value == "APPLICATION"}),
        paths_discovered=len(kwargs["paths"]),
        risk_status=kwargs["risk"].status,
    )
    return ImpactAnalysisResponse(summary=summary, generated_at=datetime.now(timezone.utc), **kwargs)

