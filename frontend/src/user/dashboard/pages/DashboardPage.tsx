import { AuthMessage } from '@/auth/components/AuthMessage';
import { useAuthStore } from '@/store/authStore';
import { OverviewMetrics } from '@/user/dashboard/components/OverviewMetrics';
import { QuickActions } from '@/user/dashboard/components/QuickActions';
import { RecentActivity } from '@/user/dashboard/components/RecentActivity';
import { WelcomeSection } from '@/user/dashboard/components/WelcomeSection';
import { WorkspaceSummary } from '@/user/dashboard/components/WorkspaceSummary';
import {
  useDashboardActivityQuery,
  useDashboardOverviewQuery,
} from '@/user/dashboard/hooks/useDashboard';

export function DashboardPage() {
  const user = useAuthStore((state) => state.user);
  const { data: overview, isLoading, isError, error } = useDashboardOverviewQuery();
  const activeWorkspaceId = overview?.active_workspace?.id ?? null;
  const { data: activityData, isLoading: activityLoading } = useDashboardActivityQuery(
    activeWorkspaceId,
    8,
  );

  if (isLoading) {
    return (
      <div
        data-testid="dashboard-loading"
        className="border border-[var(--color-border)] bg-background-secondary p-8 font-mono text-xs text-muted"
      >
        Loading workspace overview...
      </div>
    );
  }

  if (isError) {
    return (
      <AuthMessage variant="error" title="Unable to load overview">
        {error instanceof Error ? error.message : 'Failed to fetch dashboard data.'}
      </AuthMessage>
    );
  }

  const firstName =
    overview?.user_first_name ?? user?.fullName.split(' ')[0] ?? 'User';

  return (
    <div className="space-y-10" data-testid="user-dashboard-page">
      <WelcomeSection
        firstName={firstName}
        activeWorkspace={overview?.active_workspace ?? null}
      />

      {overview && <OverviewMetrics metrics={overview.metrics} />}

      <QuickActions />

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <RecentActivity
            items={activityData?.items ?? []}
            isLoading={activityLoading}
          />
        </div>
        <div className="lg:col-span-5">
          <WorkspaceSummary workspace={overview?.active_workspace ?? null} />
        </div>
      </div>
    </div>
  );
}
