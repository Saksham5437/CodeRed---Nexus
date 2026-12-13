from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.graph.models import EntityType
from app.graph.schemas import GraphEdgeOut, TraversalDirection

QuestionIntent = Literal[
    "impact_change",
    "dependencies_upstream",
    "dependents_downstream",
    "relationship_between",
    "compare_entities",
    "architecture_overview",
    "subgraph_summary",
    "entity_metadata",
]

ResponseStatus = Literal[
    "answered",
    "clarification_required",
    "not_found",
    "insufficient_data",
]

ConfidenceLevel = Literal["high", "medium", "low"]


class ExtractedEntityRef(BaseModel):
    raw_mention: str
    normalized_name: str
    inferred_type: EntityType | None = None
    from_context: bool = False


class ResolvedEntityCandidate(BaseModel):
    id: str
    name: str
    entity_type: EntityType
    abstraction_level: int
    description: str = ""
    application: str | None = None
    module: str | None = None
    database_name: str | None = None
    score: float = Field(ge=0.0, le=1.0)
    match_reason: str = ""


class GraphPathItem(BaseModel):
    node_ids: list[str]
    edge_ids: list[str]
    summary: str


class EvidenceItem(BaseModel):
    edge_id: str
    source_id: str
    source_name: str
    source_type: EntityType
    relationship_type: str
    target_id: str
    target_name: str
    target_type: EntityType
    description: str = ""
    hop: int = 1


class ConfidenceAssessment(BaseModel):
    level: ConfidenceLevel
    explanation: str


class SuggestedAction(BaseModel):
    label: str
    action_type: Literal[
        "open_explorer",
        "explore_upstream",
        "explore_downstream",
        "follow_up_query",
    ]
    node_id: str | None = None
    direction: TraversalDirection = "all"
    depth: int = 2
    highlight_node_ids: list[str] = Field(default_factory=list)
    highlight_edge_ids: list[str] = Field(default_factory=list)
    follow_up_question: str | None = None


class StructuredAIResponse(BaseModel):
    status: ResponseStatus
    intent: QuestionIntent
    answer: str
    identified_entities: list[ResolvedEntityCandidate] = Field(default_factory=list)
    relationships: list[GraphEdgeOut] = Field(default_factory=list)
    paths: list[GraphPathItem] = Field(default_factory=list)
    confirmed_facts: list[str] = Field(default_factory=list)
    potential_impacts: list[str] = Field(default_factory=list)
    relationship_explanation: str = ""
    evidence: list[EvidenceItem] = Field(default_factory=list)
    confidence: ConfidenceAssessment
    limitations: list[str] = Field(default_factory=list)
    suggested_actions: list[SuggestedAction] = Field(default_factory=list)
    clarification_candidates: list[ResolvedEntityCandidate] = Field(default_factory=list)
    cypher_audit: str | None = None


class AIMessageDto(BaseModel):
    id: str
    conversation_id: str
    role: Literal["user", "assistant"]
    content: str
    structured_response: StructuredAIResponse | None = None
    created_at: datetime


class AssistantQueryResponse(BaseModel):
    conversation_id: str
    message_id: str
    title: str
    created_at: datetime
    structured_response: StructuredAIResponse


class ConversationSummaryDto(BaseModel):
    id: str
    workspace_id: str
    title: str
    message_count: int
    last_message_preview: str | None = None
    created_at: datetime
    updated_at: datetime


class ConversationListDto(BaseModel):
    workspace_id: str
    items: list[ConversationSummaryDto]
    total: int
    offset: int
    limit: int


class ConversationDetailDto(BaseModel):
    id: str
    workspace_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[AIMessageDto]


class SuggestedQuestionDto(BaseModel):
    id: str
    question: str
    category: str
    entity_name: str | None = None


class AssistantSuggestionsResponse(BaseModel):
    workspace_id: str
    graph_connected: bool
    has_entities: bool
    suggestions: list[SuggestedQuestionDto]


class AssistantHealthResponse(BaseModel):
    status: Literal["configured", "unconfigured"]
    provider: str | None = None
    model: str | None = None
    detail: str
