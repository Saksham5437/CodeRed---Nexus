import uuid

from app.ai.providers.base import LLMProvider
from app.ai.providers.llm_provider import build_llm_provider
from app.ai.repositories.conversation_repository import ConversationRepository
from app.ai.schemas.request import AssistantQueryRequest
from app.ai.schemas.response import (
    AIMessageDto,
    AssistantHealthResponse,
    AssistantQueryResponse,
    AssistantSuggestionsResponse,
    ConversationDetailDto,
    ConversationListDto,
    ConversationSummaryDto,
    StructuredAIResponse,
    SuggestedQuestionDto,
)
from app.ai.services.entity_extractor import EntityExtractor
from app.ai.services.entity_resolver import EntityResolver
from app.ai.services.query_planner import QueryPlanner
from app.ai.services.reasoning_engine import ReasoningEngine
from app.ai.services.response_formatter import ResponseFormatter
from app.ai.utils.context_manager import (
    build_next_context_summary,
    load_bounded_context,
)
from app.config.settings import Settings
from app.core.exceptions import ConfigurationError, ForbiddenError, NotFoundError
from app.graph.connection import GraphDatabaseError
from app.graph.repository import GraphRepository
from app.models.assistant import AIConversation
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository


class AssistantService:
    """Coordinates NL extraction, workspace-scoped Neo4j retrieval, LLM reasoning, and MySQL history."""

    def __init__(
        self,
        *,
        settings: Settings,
        workspace_repo: WorkspaceRepository,
        activity_repo: ActivityRepository,
        conversation_repo: ConversationRepository,
        graph_repo: GraphRepository,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self._settings = settings
        self._workspace_repo = workspace_repo
        self._activity_repo = activity_repo
        self._conversation_repo = conversation_repo
        self._graph_repo = graph_repo
        self._injected_llm = llm_provider

    def _require_owned_workspace(self, workspace_id: str, current_user: User) -> Workspace:
        try:
            ws_uuid = uuid.UUID(workspace_id)
        except ValueError as exc:
            raise NotFoundError("Workspace not found.") from exc

        workspace = self._workspace_repo.get_by_id(ws_uuid)
        if workspace is None or workspace.is_archived:
            raise NotFoundError("Workspace not found.")
        if workspace.owner_id != current_user.id:
            raise ForbiddenError("You do not have permission to access this workspace.")
        return workspace

    def _require_owned_conversation(
        self, conversation_id: str, current_user: User, *, include_messages: bool = False
    ) -> AIConversation:
        try:
            conv_uuid = uuid.UUID(conversation_id)
        except ValueError as exc:
            raise NotFoundError("Conversation not found.") from exc

        convo = self._conversation_repo.get_by_id(conv_uuid, include_messages=include_messages)
        if convo is None:
            raise NotFoundError("Conversation not found.")
        if convo.user_id != current_user.id:
            raise ForbiddenError("You do not have permission to access this conversation.")
        return convo

    def _resolve_llm_provider(self) -> LLMProvider:
        if self._injected_llm is not None:
            return self._injected_llm
        return build_llm_provider(self._settings)

    def get_health(self) -> AssistantHealthResponse:
        if self._injected_llm is not None:
            return AssistantHealthResponse(
                status="configured",
                provider=self._injected_llm.provider_name,
                model=self._injected_llm.model_name,
                detail="LLM provider active.",
            )
        if not self._settings.is_llm_configured:
            return AssistantHealthResponse(
                status="unconfigured",
                provider=self._settings.LLM_PROVIDER.strip() or None,
                model=self._settings.LLM_MODEL.strip() or None,
                detail="Configure LLM_PROVIDER, LLM_API_KEY, and LLM_MODEL on the backend to enable AI reasoning.",
            )
        try:
            provider = build_llm_provider(self._settings)
            return AssistantHealthResponse(
                status="configured",
                provider=provider.provider_name,
                model=provider.model_name,
                detail="LLM provider configured.",
            )
        except ConfigurationError as exc:
            return AssistantHealthResponse(
                status="unconfigured",
                provider=self._settings.LLM_PROVIDER.strip() or None,
                model=self._settings.LLM_MODEL.strip() or None,
                detail=exc.message,
            )

    async def process_query(
        self,
        *,
        payload: AssistantQueryRequest,
        current_user: User,
    ) -> AssistantQueryResponse:
        workspace = self._require_owned_workspace(payload.workspace_id, current_user)

        # Require an explicitly configured LLM provider — never fabricate fake AI responses
        llm_provider = self._resolve_llm_provider()

        conversation: AIConversation | None = None
        if payload.conversation_id:
            conversation = self._require_owned_conversation(
                payload.conversation_id, current_user, include_messages=True
            )
            if str(conversation.workspace_id) != str(workspace.id):
                raise ForbiddenError(
                    "Conversation belongs to a different workspace and cannot cross workspace boundaries."
                )

        context_state = load_bounded_context(conversation)
        extractor = EntityExtractor(llm_provider)
        extraction = await extractor.extract(
            question=payload.question,
            context=context_state,
            use_llm=True,
        )

        resolver = EntityResolver(self._graph_repo)
        resolution = await resolver.resolve(
            workspace_id=str(workspace.id),
            mentions=extraction.entities,
            selected_entity_id=payload.selected_entity_id,
        )

        structured: StructuredAIResponse
        if resolution.ambiguous:
            structured = ResponseFormatter.format_clarification(
                intent=extraction.intent,
                resolution=resolution,
            )
        elif (
            extraction.entities
            and not resolution.resolved
            and extraction.intent not in ("architecture_overview", "subgraph_summary")
        ):
            structured = ResponseFormatter.format_not_found(
                intent=extraction.intent,
                resolution=resolution,
            )
        else:
            effective_depth = extraction.requested_depth or payload.max_depth
            planner = QueryPlanner(self._graph_repo)
            retrieval = await planner.execute(
                workspace_id=str(workspace.id),
                intent=extraction.intent,
                resolved_entities=resolution.resolved,
                depth=effective_depth,
            )
            reasoning = ReasoningEngine(llm_provider)
            draft = await reasoning.reason(
                question=payload.question,
                intent=extraction.intent,
                resolved_entities=resolution.resolved,
                retrieval=retrieval,
                context=context_state,
            )
            structured = ResponseFormatter.format_answered(
                intent=extraction.intent,
                resolved_entities=resolution.resolved,
                retrieval=retrieval,
                draft=draft,
            )

        # Persist conversation & turn strictly scoped to authenticated owner & workspace
        if conversation is None:
            derived_title = payload.question.strip().splitlines()[0][:72]
            conversation = self._conversation_repo.create_conversation(
                user_id=current_user.id,
                workspace_id=workspace.id,
                title=derived_title or "Intelligence Session",
            )

        self._conversation_repo.add_message(
            conversation=conversation,
            role="user",
            content=payload.question,
        )
        assistant_msg = self._conversation_repo.add_message(
            conversation=conversation,
            role="assistant",
            content=structured.answer,
            structured_response=structured.model_dump(mode="json"),
        )
        next_ctx = build_next_context_summary(
            previous=conversation.context_summary,
            identified_entities=structured.identified_entities,
            intent=structured.intent,
        )
        self._conversation_repo.update_context_summary(conversation, next_ctx)

        self._activity_repo.create(
            user_id=current_user.id,
            workspace_id=workspace.id,
            activity_type="ai_query",
            summary=f"AI query: {payload.question[:120]}",
            target_path="/app/assistant",
        )

        return AssistantQueryResponse(
            conversation_id=str(conversation.id),
            message_id=str(assistant_msg.id),
            title=conversation.title,
            created_at=assistant_msg.created_at,
            structured_response=structured,
        )

    async def get_suggestions(
        self, *, workspace_id: str, current_user: User
    ) -> AssistantSuggestionsResponse:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        try:
            nodes_map, _ = await self._graph_repo.get_workspace_snapshot(
                workspace_id=str(workspace.id), node_limit=40
            )
        except (ConfigurationError, GraphDatabaseError):
            return AssistantSuggestionsResponse(
                workspace_id=str(workspace.id),
                graph_connected=False,
                has_entities=False,
                suggestions=[],
            )

        nodes = list(nodes_map.values())
        if not nodes:
            return AssistantSuggestionsResponse(
                workspace_id=str(workspace.id),
                graph_connected=True,
                has_entities=False,
                suggestions=[],
            )

        suggestions: list[SuggestedQuestionDto] = []
        by_type = {n.entity_type.value: n for n in nodes}
        tables = [n for n in nodes if n.entity_type.value == "TABLE"]
        fields = [n for n in nodes if n.entity_type.value == "FIELD"]
        services = [n for n in nodes if n.entity_type.value in ("SERVICE", "PROGRAM", "MODULE")]
        dbs = [n for n in nodes if n.entity_type.value == "DATABASE"]

        if fields:
            f = fields[0]
            suggestions.append(
                SuggestedQuestionDto(
                    id=f"sug-impact-{f.id}",
                    question=f"What will happen if I modify {f.name}?",
                    category="Impact",
                    entity_name=f.name,
                )
            )
        if tables:
            t = tables[0]
            suggestions.append(
                SuggestedQuestionDto(
                    id=f"sug-dep-{t.id}",
                    question=f"What services or programs depend on {t.name}?",
                    category="Dependents",
                    entity_name=t.name,
                )
            )
        if services:
            s = services[0]
            suggestions.append(
                SuggestedQuestionDto(
                    id=f"sug-up-{s.id}",
                    question=f"Show the upstream dependencies of {s.name}.",
                    category="Lineage",
                    entity_name=s.name,
                )
            )
        if tables and len(services) >= 2:
            suggestions.append(
                SuggestedQuestionDto(
                    id="sug-rel-pair",
                    question=f"Find the relationship between {tables[0].name} and {services[1].name}.",
                    category="Discovery",
                    entity_name=tables[0].name,
                )
            )
        if dbs:
            suggestions.append(
                SuggestedQuestionDto(
                    id=f"sug-db-{dbs[0].id}",
                    question=f"What components read from or write to {dbs[0].name}?",
                    category="Database",
                    entity_name=dbs[0].name,
                )
            )
        if by_type:
            suggestions.append(
                SuggestedQuestionDto(
                    id="sug-arch-overview",
                    question="Explain the architecture of this workspace.",
                    category="Architecture",
                    entity_name=None,
                )
            )

        return AssistantSuggestionsResponse(
            workspace_id=str(workspace.id),
            graph_connected=True,
            has_entities=True,
            suggestions=suggestions[:6],
        )

    def create_conversation(
        self, *, workspace_id: str, title: str, current_user: User
    ) -> ConversationSummaryDto:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        convo = self._conversation_repo.create_conversation(
            user_id=current_user.id,
            workspace_id=workspace.id,
            title=title,
        )
        return ConversationSummaryDto(
            id=str(convo.id),
            workspace_id=str(convo.workspace_id),
            title=convo.title,
            message_count=0,
            last_message_preview=None,
            created_at=convo.created_at,
            updated_at=convo.updated_at,
        )

    def list_conversations(
        self,
        *,
        workspace_id: str,
        current_user: User,
        offset: int = 0,
        limit: int = 25,
    ) -> ConversationListDto:
        workspace = self._require_owned_workspace(workspace_id, current_user)
        items, total = self._conversation_repo.list_for_user_workspace(
            user_id=current_user.id,
            workspace_id=workspace.id,
            offset=offset,
            limit=limit,
        )
        summaries: list[ConversationSummaryDto] = []
        for item in items:
            msgs = list(item.messages or [])
            preview = msgs[-1].content[:120] if msgs else None
            summaries.append(
                ConversationSummaryDto(
                    id=str(item.id),
                    workspace_id=str(item.workspace_id),
                    title=item.title,
                    message_count=len(msgs),
                    last_message_preview=preview,
                    created_at=item.created_at,
                    updated_at=item.updated_at,
                )
            )
        return ConversationListDto(
            workspace_id=str(workspace.id),
            items=summaries,
            total=total,
            offset=offset,
            limit=limit,
        )

    def get_conversation(
        self, *, conversation_id: str, current_user: User
    ) -> ConversationDetailDto:
        convo = self._require_owned_conversation(
            conversation_id, current_user, include_messages=True
        )
        # Verify workspace still active/accessible
        self._require_owned_workspace(str(convo.workspace_id), current_user)

        msg_dtos: list[AIMessageDto] = []
        for msg in convo.messages or []:
            parsed_struct = (
                StructuredAIResponse.model_validate(msg.structured_response)
                if msg.structured_response
                else None
            )
            msg_dtos.append(
                AIMessageDto(
                    id=str(msg.id),
                    conversation_id=str(msg.conversation_id),
                    role=msg.role,  # type: ignore[arg-type]
                    content=msg.content,
                    structured_response=parsed_struct,
                    created_at=msg.created_at,
                )
            )

        return ConversationDetailDto(
            id=str(convo.id),
            workspace_id=str(convo.workspace_id),
            title=convo.title,
            created_at=convo.created_at,
            updated_at=convo.updated_at,
            messages=msg_dtos,
        )

    def rename_conversation(
        self, *, conversation_id: str, title: str, current_user: User
    ) -> ConversationSummaryDto:
        convo = self._require_owned_conversation(
            conversation_id, current_user, include_messages=True
        )
        updated = self._conversation_repo.rename(convo, title)
        msgs = list(updated.messages or [])
        return ConversationSummaryDto(
            id=str(updated.id),
            workspace_id=str(updated.workspace_id),
            title=updated.title,
            message_count=len(msgs),
            last_message_preview=msgs[-1].content[:120] if msgs else None,
            created_at=updated.created_at,
            updated_at=updated.updated_at,
        )

    def delete_conversation(self, *, conversation_id: str, current_user: User) -> None:
        convo = self._require_owned_conversation(conversation_id, current_user)
        self._conversation_repo.delete(convo)
