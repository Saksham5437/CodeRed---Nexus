import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.impact_analysis.schemas import ImpactAnalysisListResponse, ImpactAnalysisSummary, ImpactSummary
from app.models.impact_analysis import ImpactAnalysis


class ImpactAnalysisRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, name: str, entity_name: str,
            change_type: str, request_payload: dict, result_payload: dict) -> ImpactAnalysis:
        item = ImpactAnalysis(user_id=user_id, workspace_id=workspace_id, name=name[:160],
                              entity_name=entity_name, change_type=change_type,
                              request_payload=request_payload, result_payload=result_payload)
        self._db.add(item)
        self._db.flush()
        return item

    def list(self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, offset: int, limit: int) -> ImpactAnalysisListResponse:
        query = select(ImpactAnalysis).where(ImpactAnalysis.user_id == user_id, ImpactAnalysis.workspace_id == workspace_id)
        items = list(self._db.scalars(query.order_by(ImpactAnalysis.created_at.desc()).offset(offset).limit(limit)))
        total = int(self._db.scalar(select(func.count()).select_from(ImpactAnalysis).where(
            ImpactAnalysis.user_id == user_id, ImpactAnalysis.workspace_id == workspace_id)) or 0)
        return ImpactAnalysisListResponse(workspace_id=str(workspace_id), items=[self._summary(i) for i in items], total=total, offset=offset, limit=limit)

    def get_owned(self, analysis_id: uuid.UUID, user_id: uuid.UUID) -> ImpactAnalysis | None:
        return self._db.scalar(select(ImpactAnalysis).where(ImpactAnalysis.id == analysis_id, ImpactAnalysis.user_id == user_id))

    def delete(self, item: ImpactAnalysis) -> None:
        self._db.delete(item)

    @staticmethod
    def _summary(item: ImpactAnalysis) -> ImpactAnalysisSummary:
        summary = ImpactSummary.model_validate(item.result_payload["summary"])
        return ImpactAnalysisSummary(id=str(item.id), workspace_id=str(item.workspace_id), name=item.name,
            entity_name=item.entity_name, change_type=item.change_type, created_at=item.created_at, summary=summary)

