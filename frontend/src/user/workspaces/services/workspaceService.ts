import { apiClient } from '@/services/apiClient';
import type { WorkspaceDto, WorkspaceListDto } from '@/user/types/user.types';

export interface CreateWorkspaceInput {
  readonly name: string;
  readonly description: string;
}

export interface UpdateWorkspaceInput {
  readonly name?: string;
  readonly description?: string;
}

export const workspaceService = {
  list: (includeArchived = false) =>
    apiClient.get<WorkspaceListDto>('/workspaces', {
      query: includeArchived ? { include_archived: true } : undefined,
    }),

  getById: (workspaceId: string) =>
    apiClient.get<WorkspaceDto>(`/workspaces/${workspaceId}`),

  create: (input: CreateWorkspaceInput) =>
    apiClient.post<WorkspaceDto>('/workspaces', input),

  update: (workspaceId: string, input: UpdateWorkspaceInput) =>
    apiClient.patch<WorkspaceDto>(`/workspaces/${workspaceId}`, input),

  activate: (workspaceId: string) =>
    apiClient.post<WorkspaceDto>(`/workspaces/${workspaceId}/activate`),

  archive: (workspaceId: string) =>
    apiClient.delete<void>(`/workspaces/${workspaceId}`),
};
