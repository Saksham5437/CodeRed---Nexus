import { apiClient } from '@/services/apiClient';
import type { GlobalSearchResponseDto, SearchScope } from '@/user/types/user.types';

export const searchService = {
  search: (query: string, scope: SearchScope = 'all', workspaceId?: string | null) =>
    apiClient.get<GlobalSearchResponseDto>('/search', {
      query: {
        q: query,
        scope,
        ...(workspaceId ? { workspace_id: workspaceId } : {}),
      },
    }),
};
