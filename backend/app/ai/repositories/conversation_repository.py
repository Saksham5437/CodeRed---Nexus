import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models.assistant import AIConversation, AIMessage
from app.models.user import utc_now
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[AIConversation]):
    """MySQL persistence for user and workspace-scoped AI assistant conversations."""

    def create_conversation(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        title: str,
        context_summary: dict[str, Any] | None = None,
    ) -> AIConversation:
        convo = AIConversation(
            user_id=user_id,
            workspace_id=workspace_id,
            title=title[:160],
            context_summary=context_summary,
        )
        self.session.add(convo)
        self.session.flush()
        self.session.refresh(convo)
        return convo

    def get_by_id(
        self, conversation_id: uuid.UUID, *, include_messages: bool = False
    ) -> AIConversation | None:
        stmt = select(AIConversation).where(AIConversation.id == conversation_id)
        if include_messages:
            stmt = stmt.options(selectinload(AIConversation.messages))
        return self.session.execute(stmt).scalar_one_or_none()

    def list_for_user_workspace(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        offset: int = 0,
        limit: int = 25,
    ) -> tuple[list[AIConversation], int]:
        base = (
            select(AIConversation)
            .where(
                AIConversation.user_id == user_id,
                AIConversation.workspace_id == workspace_id,
            )
        )
        count_stmt = select(func.count(AIConversation.id)).where(
            AIConversation.user_id == user_id,
            AIConversation.workspace_id == workspace_id,
        )
        total = int(self.session.execute(count_stmt).scalar_one() or 0)
        items = list(
            self.session.execute(
                base.options(selectinload(AIConversation.messages))
                .order_by(AIConversation.updated_at.desc())
                .offset(max(0, offset))
                .limit(min(50, max(1, limit)))
            )
            .scalars()
            .all()
        )
        return items, total

    def add_message(
        self,
        *,
        conversation: AIConversation,
        role: str,
        content: str,
        structured_response: dict[str, Any] | None = None,
    ) -> AIMessage:
        message = AIMessage(
            conversation_id=conversation.id,
            role=role,
            content=content,
            structured_response=structured_response,
        )
        self.session.add(message)
        conversation.updated_at = utc_now()
        self.session.flush()
        self.session.refresh(message)
        return message

    def update_context_summary(
        self, conversation: AIConversation, context_summary: dict[str, Any]
    ) -> None:
        conversation.context_summary = context_summary
        conversation.updated_at = utc_now()
        self.session.flush()

    def rename(self, conversation: AIConversation, title: str) -> AIConversation:
        conversation.title = title[:160]
        conversation.updated_at = utc_now()
        self.session.flush()
        self.session.refresh(conversation)
        return conversation

    def delete(self, conversation: AIConversation) -> None:
        self.session.delete(conversation)
        self.session.flush()
