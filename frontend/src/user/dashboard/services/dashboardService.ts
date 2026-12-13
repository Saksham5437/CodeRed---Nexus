import { apiClient } from '@/services/apiClient';
import type { ActivityListDto, DashboardOverviewDto } from '@/user/types/user.types';

export const dashboardService = {
  getOverview: (workspaceId?: string | null) =>
    apiClient.get<DashboardOverviewDto>('/dashboard/overview', {
      query: workspaceId ? { workspace_id: workspaceId } : undefined,
    }),

  getActivity: (workspaceId?: string | null, limit = 20) =>
    apiClient.get<ActivityListDto>('/dashboard/activity', {
      query: {
        ...(workspaceId ? { workspace_id: workspaceId } : {}),
        limit,
      },
    }),
};
