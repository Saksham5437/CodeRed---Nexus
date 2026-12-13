import type { GraphEdgeDto, GraphNodeDto } from '@/user/explorer/types/graph.types';

export type ChangeType = 'MODIFY_FIELD' | 'MODIFY_TABLE_STRUCTURE' | 'CHANGE_API_CONTRACT' | 'MODIFY_BUSINESS_RULE' | 'MODIFY_PROGRAM' | 'MODIFY_SERVICE' | 'DEPRECATE_COMPONENT' | 'REMOVE_COMPONENT';
export type ImpactView = 'all' | 'direct' | 'indirect' | 'upstream' | 'downstream';
export interface ImpactPath { source_id: string; target_id: string; node_ids: string[]; relationship_types: string[]; length: number; evidence: string[] }
export interface AffectedComponent { node: GraphNodeDto; classification: 'DIRECT' | 'INDIRECT' | 'TRANSITIVE' | 'POTENTIAL' | 'UNKNOWN'; depth: number; relationship_path: string[]; relationship_types: string[]; criticality: string | null; evidence_status: 'confirmed' | 'inferred' | 'insufficient'; evidence: string[] }
export interface RiskAssessment { status: 'complete' | 'incomplete'; category: 'LOW' | 'MEDIUM' | 'HIGH' | 'UNDETERMINED'; factors: string[]; evidence: string[]; missing_information: string[]; recommended_actions: string[] }
export interface ImpactSummary { total_affected: number; direct: number; indirect: number; transitive: number; applications_involved: number; paths_discovered: number; risk_status: string }
export interface ImpactAnalysis { id: string | null; workspace_id: string; entity: GraphNodeDto; change_type: ChangeType; change_description: string; depth: number; direction: string; summary: ImpactSummary; nodes: GraphNodeDto[]; edges: GraphEdgeDto[]; affected_components: AffectedComponent[]; paths: ImpactPath[]; risk: RiskAssessment; recommendations: string[]; generated_at: string | null }
export interface ImpactList { workspace_id: string; items: Array<{ id: string; workspace_id: string; name: string; entity_name: string; change_type: ChangeType; created_at: string; summary: ImpactSummary }>; total: number; offset: number; limit: number }
export interface EntityPreview { workspace_id: string; entity: GraphNodeDto; direct_relationship_count: number; incoming_relationships: GraphEdgeDto[]; outgoing_relationships: GraphEdgeDto[]; connected_nodes: GraphNodeDto[] }

