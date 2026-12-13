import { useQuery } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import { searchService } from '@/user/search/services/searchService';
import type { SearchScope } from '@/user/types/user.types';

export function useGlobalSearchQuery(
  query: string,
  scope: SearchScope,
  workspaceId?: string | null,
) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const trimmed = query.trim();

  return useQuery({
    queryKey: ['user', 'search', trimmed, scope, workspaceId ?? 'all'],
    queryFn: () => searchService.search(trimmed, scope, workspaceId),
    enabled: isAuthenticated && trimmed.length > 0,
    staleTime: 15_000,
  });
}
