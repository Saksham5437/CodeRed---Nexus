import { apiClient } from '@/services/apiClient';
import type {
  EntityType,
  GraphNodeDetailDto,
  GraphNodeListDto,
  GraphOverviewDto,
  GraphRelationshipListDto,
  GraphSearchDto,
  GraphStatisticsDto,
  GraphSubgraphDto,
  GraphTraversalDto,
  RelationshipType,
  SeedDemoGraphDto,
  TraversalDirection,
} from '@/user/explorer/types/graph.types';

export interface ExpandGraphInput {
  readonly workspace_id: string;
  readonly node_id: string;
  readonly depth?: number;
  readonly direction?: TraversalDirection;
  readonly existing_node_ids: readonly string[];
  readonly entity_types?: readonly EntityType[];
  readonly relationship_types?: readonly RelationshipType[];
  readonly limit?: number;
}

export interface SubgraphQueryInput {
  readonly workspace_id: string;
  readonly root_node_id?: string | null;
  readonly abstraction_level?: number | null;
  readonly entity_types?: readonly EntityType[];
  readonly relationship_types?: readonly RelationshipType[];
  readonly application?: string | null;
  readonly module?: string | null;
  readonly database_name?: string | null;
  readonly direction?: TraversalDirection;
  readonly depth?: number;
  readonly limit?: number;
}

export const graphService = {
  getOverview: (workspaceId: string, abstractionLevel = 2, limit = 80) =>
    apiClient.get<GraphOverviewDto>('/graph/overview', {
      query: {
        workspace_id: workspaceId,
        abstraction_level: abstractionLevel,
        limit,
      },
    }),

  listNodes: (
    workspaceId: string,
    params?: { offset?: number; limit?: number; search?: string },
  ) =>
    apiClient.get<GraphNodeListDto>('/graph/nodes', {
      query: {
        workspace_id: workspaceId,
        offset: params?.offset ?? 0,
        limit: params?.limit ?? 50,
        search: params?.search,
      },
    }),

  getNodeDetail: (workspaceId: string, nodeId: string) =>
    apiClient.get<GraphNodeDetailDto>(`/graph/nodes/${encodeURIComponent(nodeId)}`, {
      query: { workspace_id: workspaceId },
    }),

  getNeighbors: (
    workspaceId: string,
    nodeId: string,
    direction: TraversalDirection = 'all',
  ) =>
    apiClient.get<GraphTraversalDto>(
      `/graph/nodes/${encodeURIComponent(nodeId)}/neighbors`,
      {
        query: { workspace_id: workspaceId, direction },
      },
    ),

  getDependencies: (workspaceId: string, nodeId: string, depth = 2) =>
    apiClient.get<GraphTraversalDto>(
      `/graph/nodes/${encodeURIComponent(nodeId)}/dependencies`,
      {
        query: { workspace_id: workspaceId, depth },
      },
    ),

  getDependents: (workspaceId: string, nodeId: string, depth = 2) =>
    apiClient.get<GraphTraversalDto>(
      `/graph/nodes/${encodeURIComponent(nodeId)}/dependents`,
      {
        query: { workspace_id: workspaceId, depth },
      },
    ),

  listRelationships: (workspaceId: string, offset = 0, limit = 50) =>
    apiClient.get<GraphRelationshipListDto>('/graph/relationships', {
      query: { workspace_id: workspaceId, offset, limit },
    }),

  search: (workspaceId: string, query: string, entityType?: EntityType) =>
    apiClient.get<GraphSearchDto>('/graph/search', {
      query: {
        workspace_id: workspaceId,
        q: query,
        ...(entityType ? { entity_type: entityType } : {}),
      },
    }),

  expand: (input: ExpandGraphInput) =>
    apiClient.post<GraphSubgraphDto>('/graph/expand', input),

  subgraph: (input: SubgraphQueryInput) =>
    apiClient.post<GraphSubgraphDto>('/graph/subgraph', input),

  getStatistics: (workspaceId: string) =>
    apiClient.get<GraphStatisticsDto>('/graph/statistics', {
      query: { workspace_id: workspaceId },
    }),

  seedDemo: (workspaceId: string) =>
    apiClient.post<SeedDemoGraphDto>('/graph/demo-seed', {
      workspace_id: workspaceId,
    }),
};
