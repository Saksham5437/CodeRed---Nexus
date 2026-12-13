import { AuthMessage } from '@/auth/components/AuthMessage';
import { ROUTES } from '@/app/config/routes';
import { useDashboardActivityQuery } from '@/user/dashboard/hooks/useDashboard';
import { EmptyState } from '@/user/shared/EmptyState';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

export function HistoryPage() {
  const { data: workspaceData } = useWorkspacesQuery();
  const activeWorkspaceId = workspaceData?.active_workspace_id ?? null;
  const { data, isLoading, isError, error } = useDashboardActivityQuery(
    activeWorkspaceId,
    50,
  );

  const items = data?.items ?? [];

  return (
    <div className="space-y-8" data-testid="history-page">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-teal">
          <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
          Audit & Activity
        </p>
        <h1 className="heading-display-lg mt-3">Exploration History</h1>
        <p className="body-regular mt-2 max-w-2xl text-foreground-secondary">
          Chronological log of workspace mutations, searches, and exploration sessions.
        </p>
      </div>

      {isLoading && (
        <div className="border border-[var(--color-border)] bg-background-secondary p-6 font-mono text-xs text-muted">
          Loading exploration history...
        </div>
      )}

      {isError && (
        <AuthMessage variant="error" title="Unable to load history">
          {error instanceof Error ? error.message : 'Failed to load activity records.'}
        </AuthMessage>
      )}

      {!isLoading && !isError && items.length === 0 && (
        <EmptyState
          kicker="No History"
          title="No recorded explorations yet."
          description="Your workspace creations, switches, searches, and graph explorations will appear here chronologically."
          actionLabel="Return to Overview"
          actionTo={ROUTES.USER.DASHBOARD}
        />
      )}

      {items.length > 0 && (
        <ul className="divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background-secondary">
          {items.map((item) => (
            <li
              key={item.id}
              className="flex flex-col justify-between gap-2 px-6 py-4 sm:flex-row sm:items-center"
            >
              <div>
                <p className="font-body text-sm text-foreground">{item.summary}</p>
                <p className="mt-0.5 font-mono text-[10px] uppercase tracking-[0.12em] text-teal">
                  {item.activity_type.replace(/_/g, ' ')}
                </p>
              </div>
              <time
                dateTime={item.created_at}
                className="font-mono text-xs text-muted"
              >
                {new Date(item.created_at).toLocaleString()}
              </time>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
