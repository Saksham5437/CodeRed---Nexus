import { useMutation, useQuery } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import { impactService } from '@/user/impact-analysis/services/impactService';
import type { ChangeType } from '@/user/impact-analysis/types/impact.types';

export function useImpactSearch(workspaceId: string, search: string) {
  return useQuery({ queryKey: ['impact', 'search', workspaceId, search], queryFn: () => impactService.searchEntities(workspaceId, search), enabled: useAuthStore((s) => s.isAuthenticated) && Boolean(workspaceId) && search.trim().length > 1, staleTime: 15_000 });
}
export function useImpactPreview(workspaceId: string, entityId: string | null) {
  return useQuery({ queryKey: ['impact', 'preview', workspaceId, entityId], queryFn: () => impactService.preview(workspaceId, entityId as string), enabled: Boolean(workspaceId && entityId), staleTime: 15_000 });
}
export function useImpactAnalysis() {
  return useMutation({ mutationFn: (input: { workspace_id: string; entity_id: string; change_type: ChangeType; change_description: string; depth: number; direction: 'all' | 'upstream' | 'downstream' }) => impactService.analyze(input) });
}

