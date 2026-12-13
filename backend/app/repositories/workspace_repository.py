import uuid
from datetime import datetime

from sqlalchemy import func, or_, select, update

from app.models.user import Session, utc_now
from app.models.workspace import (
    UserNotification,
    UserPreference,
    Workspace,
    WorkspaceActivity,
)
from app.repositories.base import BaseRepository


class WorkspaceRepository(BaseRepository[Workspace]):
    """MySQL data access for Workspaces."""

    def list_for_owner(
        self, owner_id: uuid.UUID, *, include_archived: bool = False
    ) -> list[Workspace]:
        stmt = select(Workspace).where(Workspace.owner_id == owner_id)
        if not include_archived:
            stmt = stmt.where(Workspace.is_archived.is_(False))
        stmt = stmt.order_by(Workspace.created_at.desc())
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_by_id(self, workspace_id: uuid.UUID) -> Workspace | None:
        result = self.session.execute(
            select(Workspace).where(Workspace.id == workspace_id)
        )
        return result.scalar_one_or_none()

    def create(
        self,
        *,
        owner_id: uuid.UUID,
        name: str,
        description: str,
    ) -> Workspace:
        workspace = Workspace(
            owner_id=owner_id,
            name=name,
            description=description,
        )
        self.session.add(workspace)
        self.session.flush()
        self.session.refresh(workspace)
        return workspace

    def search_for_owner(self, owner_id: uuid.UUID, query: str) -> list[Workspace]:
        pattern = f"%{query.strip()}%"
        stmt = (
            select(Workspace)
            .where(
                Workspace.owner_id == owner_id,
                Workspace.is_archived.is_(False),
                or_(
                    Workspace.name.ilike(pattern),
                    Workspace.description.ilike(pattern),
                ),
            )
            .order_by(Workspace.updated_at.desc())
            .limit(20)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())


class ActivityRepository(BaseRepository[WorkspaceActivity]):
    """MySQL data access for WorkspaceActivity records."""

    def create(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID | None,
        activity_type: str,
        summary: str,
        target_path: str | None = None,
    ) -> WorkspaceActivity:
        record = WorkspaceActivity(
            user_id=user_id,
            workspace_id=workspace_id,
            activity_type=activity_type,
            summary=summary,
            target_path=target_path,
        )
        self.session.add(record)
        self.session.flush()
        self.session.refresh(record)
        return record

    def list_recent_for_user(
        self,
        user_id: uuid.UUID,
        *,
        workspace_id: uuid.UUID | None = None,
        limit: int = 20,
    ) -> list[WorkspaceActivity]:
        stmt = select(WorkspaceActivity).where(WorkspaceActivity.user_id == user_id)
        if workspace_id is not None:
            stmt = stmt.where(
                or_(
                    WorkspaceActivity.workspace_id == workspace_id,
                    WorkspaceActivity.workspace_id.is_(None),
                )
            )
        stmt = stmt.order_by(WorkspaceActivity.created_at.desc()).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def count_recent_explorations(
        self, user_id: uuid.UUID, workspace_id: uuid.UUID | None = None
    ) -> int:
        stmt = select(func.count(WorkspaceActivity.id)).where(
            WorkspaceActivity.user_id == user_id
        )
        if workspace_id is not None:
            stmt = stmt.where(WorkspaceActivity.workspace_id == workspace_id)
        result = self.session.execute(stmt)
        return int(result.scalar_one() or 0)


class NotificationRepository(BaseRepository[UserNotification]):
    """MySQL data access for user notifications."""

    def create(
        self,
        *,
        user_id: uuid.UUID,
        level: str,
        title: str,
        message: str,
    ) -> UserNotification:
        record = UserNotification(
            user_id=user_id,
            level=level,
            title=title,
            message=message,
        )
        self.session.add(record)
        self.session.flush()
        self.session.refresh(record)
        return record

    def list_active_for_user(
        self, user_id: uuid.UUID, *, limit: int = 30
    ) -> list[UserNotification]:
        stmt = (
            select(UserNotification)
            .where(
                UserNotification.user_id == user_id,
                UserNotification.dismissed_at.is_(None),
            )
            .order_by(UserNotification.created_at.desc())
            .limit(limit)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_by_id(self, notification_id: uuid.UUID) -> UserNotification | None:
        result = self.session.execute(
            select(UserNotification).where(UserNotification.id == notification_id)
        )
        return result.scalar_one_or_none()

    def mark_all_read(self, user_id: uuid.UUID) -> None:
        self.session.execute(
            update(UserNotification)
            .where(
                UserNotification.user_id == user_id,
                UserNotification.dismissed_at.is_(None),
                UserNotification.is_read.is_(False),
            )
            .values(is_read=True)
        )
        self.session.flush()


class PreferenceRepository(BaseRepository[UserPreference]):
    """MySQL data access for UserPreference."""

    def get_or_create(self, user_id: uuid.UUID) -> UserPreference:
        result = self.session.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        pref = result.scalar_one_or_none()
        if pref is None:
            pref = UserPreference(user_id=user_id)
            self.session.add(pref)
            self.session.flush()
            self.session.refresh(pref)
        return pref


class UserSessionReadRepository(BaseRepository[Session]):
    """Reads and revokes active user sessions for settings security management."""

    def list_for_user(self, user_id: uuid.UUID) -> list[Session]:
        stmt = (
            select(Session)
            .where(Session.user_id == user_id)
            .order_by(Session.created_at.desc())
            .limit(15)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_by_id(self, session_id: uuid.UUID) -> Session | None:
        result = self.session.execute(
            select(Session).where(Session.id == session_id)
        )
        return result.scalar_one_or_none()

    def revoke(self, record: Session, revoked_at: datetime | None = None) -> None:
        record.revoked_at = revoked_at or utc_now()
        self.session.flush()
