import { Link } from 'react-router-dom';
import { ROUTES } from '@/app/config/routes';
import { EmptyState } from '@/user/shared/EmptyState';
import type { ActivityItemDto } from '@/user/types/user.types';

interface RecentActivityProps {
  readonly items: readonly ActivityItemDto[];
  readonly isLoading: boolean;
}

function formatTimestamp(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function RecentActivity({ items, isLoading }: RecentActivityProps) {
  return (
    <section aria-labelledby="recent-activity-heading" className="space-y-4">
      <div className="flex items-center justify-between">
        <h2
          id="recent-activity-heading"
          className="label-kicker text-[11px] text-foreground-secondary"
        >
          Recent Activity
        </h2>
        <Link
          to={ROUTES.USER.HISTORY}
          className="font-body text-[11px] uppercase tracking-[0.1em] text-muted transition-colors duration-fast hover:text-amber"
        >
          View all
        </Link>
      </div>

      {isLoading ? (
        <div className="border border-[var(--color-border)] bg-background-secondary p-6 font-mono text-xs text-muted">
          Loading recent activity...
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          kicker="No Activity Yet"
          title="No exploration history recorded."
          description="Create a workspace, search entities, or open an analysis view to begin building your audit trail."
          actionLabel="Manage Workspaces"
          actionTo={ROUTES.USER.WORKSPACES}
        />
      ) : (
        <ul
          data-testid="recent-activity-list"
          className="divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background-secondary"
        >
          {items.map((item) => (
            <li
              key={item.id}
              className="flex flex-col justify-between gap-2 px-5 py-4 sm:flex-row sm:items-center"
            >
              <div className="min-w-0">
                <p className="font-body text-xs font-medium text-foreground">
                  {item.summary}
                </p>
                <p className="mt-0.5 font-mono text-[10px] uppercase tracking-[0.1em] text-teal">
                  {item.activity_type.replace(/_/g, ' ')}
                </p>
              </div>
              <time
                dateTime={item.created_at}
                className="shrink-0 font-mono text-[11px] text-muted"
              >
                {formatTimestamp(item.created_at)}
              </time>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
