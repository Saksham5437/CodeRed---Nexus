import { apiClient } from '@/services/apiClient';
import type { ChangeType, EntityPreview, ImpactAnalysis, ImpactList } from '@/user/impact-analysis/types/impact.types';

export const impactService = {
  searchEntities: (workspaceId: string, search: string) => apiClient.get<{ items: import('@/user/explorer/types/graph.types').GraphNodeDto[] }>('/graph/nodes', { query: { workspace_id: workspaceId, search, limit: 20 } }),
  preview: (workspaceId: string, entityId: string) => apiClient.get<EntityPreview>(`/impact/entities/${encodeURIComponent(entityId)}/preview`, { query: { workspace_id: workspaceId } }),
  analyze: (input: { workspace_id: string; entity_id: string; change_type: ChangeType; change_description: string; depth: number; direction: 'all' | 'upstream' | 'downstream' }) => apiClient.post<ImpactAnalysis>('/impact/analyze', input),
  list: (workspaceId: string) => apiClient.get<ImpactList>('/impact/analyses', { query: { workspace_id: workspaceId } }),
};

