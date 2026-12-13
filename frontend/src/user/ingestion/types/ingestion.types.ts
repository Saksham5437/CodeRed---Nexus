import type { EntityType, RelationshipType } from '@/user/explorer/types/graph.types';
export type IngestionStatus = 'QUEUED' | 'PARSING' | 'VALIDATING' | 'READY_FOR_REVIEW' | 'APPROVED' | 'PUBLISHED' | 'REJECTED' | 'FAILED';
export interface IngestionCandidate { id: string; entity_type?: EntityType; name?: string; source_id?: string; target_id?: string; relationship_type?: RelationshipType; status: 'valid' | 'duplicate' | 'error'; errors: string[] }
export interface IngestionJob { id: string; workspace_id: string; source_name: string; source_format: string; status: IngestionStatus; stage: string; progress: number; entity_count: number; relationship_count: number; valid_entity_count: number; valid_relationship_count: number; error_count: number; duplicate_count: number; error_message: string | null; created_at: string; completed_at: string | null; entities?: IngestionCandidate[]; relationships?: IngestionCandidate[] }
export interface IngestionList { workspace_id: string; items: IngestionJob[]; total: number; offset: number; limit: number }

