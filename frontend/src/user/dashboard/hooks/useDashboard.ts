import { useQuery } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import { dashboardService } from '@/user/dashboard/services/dashboardService';

export function useDashboardOverviewQuery(workspaceId?: string | null) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: ['user', 'dashboard', 'overview', workspaceId ?? 'default'],
    queryFn: () => dashboardService.getOverview(workspaceId),
    enabled: isAuthenticated,
    staleTime: 20_000,
  });
}

export function useDashboardActivityQuery(workspaceId?: string | null, limit = 20) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: ['user', 'dashboard', 'activity', workspaceId ?? 'default', limit],
    queryFn: () => dashboardService.getActivity(workspaceId, limit),
    enabled: isAuthenticated,
    staleTime: 20_000,
  });
}
