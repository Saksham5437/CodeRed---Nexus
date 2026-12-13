import type { EntityType, GraphEdgeDto, TraversalDirection } from '@/user/explorer/types/graph.types';

export interface SuggestedQuestion { id: string; question: string; category: string; entity_name: string | null }
export interface AssistantSuggestions { workspace_id: string; graph_connected: boolean; has_entities: boolean; suggestions: SuggestedQuestion[] }
export interface EvidenceItem { edge_id: string; source_id: string; source_name: string; source_type: EntityType; relationship_type: string; target_id: string; target_name: string; target_type: EntityType; description: string; hop: number }
export interface ResolvedEntity { id: string; name: string; entity_type: EntityType; abstraction_level: number; description: string; application: string | null; module: string | null; database_name: string | null; score: number; match_reason: string }
export interface SuggestedAction { label: string; action_type: 'open_explorer' | 'explore_upstream' | 'explore_downstream' | 'follow_up_query'; node_id: string | null; direction: TraversalDirection; depth: number; highlight_node_ids: string[]; highlight_edge_ids: string[]; follow_up_question: string | null }
export interface StructuredAIResponse { status: string; intent: string; answer: string; identified_entities: ResolvedEntity[]; relationships: GraphEdgeDto[]; confirmed_facts: string[]; potential_impacts: string[]; relationship_explanation: string; evidence: EvidenceItem[]; confidence: { level: string; explanation: string }; limitations: string[]; suggested_actions: SuggestedAction[]; cypher_audit: string | null }
export interface AssistantQueryResponse { conversation_id: string; message_id: string; title: string; created_at: string; structured_response: StructuredAIResponse }
export interface ConversationSummary { id: string; workspace_id: string; title: string; message_count: number; last_message_preview: string | null; created_at: string; updated_at: string }
export interface ConversationList { workspace_id: string; items: ConversationSummary[]; total: number; offset: number; limit: number }

