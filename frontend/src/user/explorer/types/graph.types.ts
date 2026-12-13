export type EntityType =
  | 'APPLICATION'
  | 'MODULE'
  | 'PROGRAM'
  | 'FUNCTION'
  | 'DATABASE'
  | 'TABLE'
  | 'FIELD'
  | 'BUSINESS_RULE'
  | 'API'
  | 'SERVICE'
  | 'REPORT';

export type RelationshipType =
  | 'CONTAINS'
  | 'CALLS'
  | 'READS_FROM'
  | 'WRITES_TO'
  | 'DEPENDS_ON'
  | 'IMPLEMENTS'
  | 'USES'
  | 'REFERENCES'
  | 'EXPOSES'
  | 'TRIGGERS'
  | 'DERIVES_FROM';

export type TraversalDirection = 'all' | 'upstream' | 'downstream';

export type GraphLayoutName = 'fcose' | 'dagre' | 'cose' | 'circle' | 'grid';

export type AbstractionLevel = 1 | 2 | 3 | 4 | 5;

export interface GraphNodeDto {
  readonly id: string;
  readonly name: string;
  readonly entity_type: EntityType;
  readonly workspace_id: string;
  readonly abstraction_level: number;
  readonly description: string;
  readonly application: string | null;
  readonly module: string | null;
  readonly database_name: string | null;
  readonly source: string | null;
  readonly is_demo: boolean;
  readonly created_at: string | null;
  readonly metadata: Record<string, unknown>;
}

export interface GraphEdgeDto {
  readonly id: string;
  readonly source: string;
  readonly target: string;
  readonly relationship_type: RelationshipType;
  readonly workspace_id: string;
  readonly direction: 'directed';
  readonly description: string;
  readonly is_demo: boolean;
  readonly metadata: Record<string, unknown>;
}

export interface GraphOverviewDto {
  readonly workspace_id: string;
  readonly abstraction_level: number;
  readonly level_label: string;
  readonly is_demo_dataset: boolean;
  readonly nodes: readonly GraphNodeDto[];
  readonly edges: readonly GraphEdgeDto[];
  readonly total_nodes: number;
  readonly total_edges: number;
}

export interface GraphNodeListDto {
  readonly workspace_id: string;
  readonly items: readonly GraphNodeDto[];
  readonly total: number;
  readonly offset: number;
  readonly limit: number;
}

export interface GraphNodeDetailDto {
  readonly node: GraphNodeDto;
  readonly incoming_relationships: readonly GraphEdgeDto[];
  readonly outgoing_relationships: readonly GraphEdgeDto[];
  readonly connected_nodes: readonly GraphNodeDto[];
  readonly connected_count: number;
}

export interface GraphTraversalDto {
  readonly workspace_id: string;
  readonly root_node_id: string;
  readonly direction: TraversalDirection;
  readonly depth: number;
  readonly nodes: readonly GraphNodeDto[];
  readonly edges: readonly GraphEdgeDto[];
}

export interface GraphRelationshipListDto {
  readonly workspace_id: string;
  readonly items: readonly GraphEdgeDto[];
  readonly total: number;
  readonly offset: number;
  readonly limit: number;
}

export interface GraphSearchDto {
  readonly workspace_id: string;
  readonly query: string;
  readonly items: readonly GraphNodeDto[];
}

export interface GraphSubgraphDto {
  readonly workspace_id: string;
  readonly nodes: readonly GraphNodeDto[];
  readonly edges: readonly GraphEdgeDto[];
  readonly truncated: boolean;
}

export interface GraphStatisticsDto {
  readonly workspace_id: string;
  readonly total_nodes: number;
  readonly total_relationships: number;
  readonly entity_type_counts: Record<string, number>;
  readonly relationship_type_counts: Record<string, number>;
  readonly applications: readonly string[];
  readonly modules: readonly string[];
  readonly databases: readonly string[];
  readonly is_demo_dataset: boolean;
}

export interface SeedDemoGraphDto {
  readonly workspace_id: string;
  readonly nodes_created: number;
  readonly relationships_created: number;
  readonly is_demo_dataset: boolean;
  readonly message: string;
}

export interface GraphFilterState {
  entityTypes: EntityType[];
  relationshipTypes: RelationshipType[];
  application: string;
  module: string;
  databaseName: string;
  direction: TraversalDirection;
  depth: number;
}

export const ALL_ENTITY_TYPES: readonly EntityType[] = [
  'APPLICATION',
  'MODULE',
  'PROGRAM',
  'FUNCTION',
  'DATABASE',
  'TABLE',
  'FIELD',
  'BUSINESS_RULE',
  'API',
  'SERVICE',
  'REPORT',
];

export const ALL_RELATIONSHIP_TYPES: readonly RelationshipType[] = [
  'CONTAINS',
  'CALLS',
  'READS_FROM',
  'WRITES_TO',
  'DEPENDS_ON',
  'IMPLEMENTS',
  'USES',
  'REFERENCES',
  'EXPOSES',
  'TRIGGERS',
  'DERIVES_FROM',
];

export const ABSTRACTION_LEVELS: readonly {
  level: AbstractionLevel;
  shortLabel: string;
  label: string;
}[] = [
  { level: 1, shortLabel: 'L1', label: 'Enterprise Architecture' },
  { level: 2, shortLabel: 'L2', label: 'Applications & Systems' },
  { level: 3, shortLabel: 'L3', label: 'Modules & Programs' },
  { level: 4, shortLabel: 'L4', label: 'Functions & APIs' },
  { level: 5, shortLabel: 'L5', label: 'Databases, Tables & Fields' },
];
