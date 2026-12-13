import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { EmptyState } from '@/user/shared/EmptyState';
import type { WorkspaceDto } from '@/user/types/user.types';

interface WorkspaceSummaryProps {
  readonly workspace: WorkspaceDto | null;
}

export function WorkspaceSummary({ workspace }: WorkspaceSummaryProps) {
  return (
    <section aria-labelledby="workspace-summary-heading" className="space-y-4">
      <h2
        id="workspace-summary-heading"
        className="label-kicker text-[11px] text-foreground-secondary"
      >
        Workspace Summary
      </h2>

      {!workspace ? (
        <EmptyState
          kicker="No Active Workspace"
          title="Nothing connected yet."
          description="Create your first enterprise workspace to organize knowledge graph connections, data sources, and dependency analyses."
          actionLabel="Create Workspace"
          actionTo={ROUTES.USER.WORKSPACES}
        />
      ) : (
        <div
          data-testid="workspace-summary-card"
          className="flex flex-col justify-between border border-[var(--color-border)] bg-background-secondary p-6"
        >
          <div>
            <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-4">
              <h3 className="heading-section text-lg">{workspace.name}</h3>
              <span className="flex items-center gap-1.5 font-mono text-[11px] uppercase text-amber">
                <span
                  aria-hidden="true"
                  className={`h-1.5 w-1.5 rounded-full ${
                    workspace.graph_status === 'connected' ? 'bg-teal' : 'bg-amber'
                  }`}
                />
                {workspace.graph_status}
              </span>
            </div>

            <p className="body-small mt-4 text-foreground-secondary">
              {workspace.description || 'No description added for this workspace.'}
            </p>

            <dl className="mt-6 space-y-2.5 border-t border-[var(--color-border)] pt-4 text-xs">
              <div className="flex items-center justify-between">
                <dt className="text-muted">Data sources</dt>
                <dd className="font-mono text-foreground-secondary">
                  {workspace.data_source_status}
                </dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-muted">Last synchronization</dt>
                <dd className="font-mono text-foreground-secondary">
                  {workspace.last_synced_at
                    ? new Date(workspace.last_synced_at).toLocaleString()
                    : 'Not yet synchronized'}
                </dd>
              </div>
            </dl>
          </div>

          <div className="mt-6 border-t border-[var(--color-border)] pt-4">
            <Link
              to={ROUTES.USER.WORKSPACES}
              className="inline-flex items-center gap-2 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:text-amber"
            >
              Manage workspace details
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
        </div>
      )}
    </section>
  );
}
