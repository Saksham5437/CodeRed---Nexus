import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

interface ModuleBoundaryPageProps {
  readonly kicker: string;
  readonly title: string;
  readonly description: string;
  readonly integrationPhase: string;
  readonly plannedCapabilities: readonly string[];
}

/**
 * Clean architectural entry point for future graph, AI, and impact-analysis modules.
 * Displays active workspace context honestly without simulating unfinished engines.
 */
export function ModuleBoundaryPage({
  kicker,
  title,
  description,
  integrationPhase,
  plannedCapabilities,
}: ModuleBoundaryPageProps) {
  const { data: workspaceData } = useWorkspacesQuery();
  const activeWorkspace = workspaceData?.items.find((ws) => ws.is_active_context);

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-amber">
          <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
          {kicker}
        </p>
        <h1 className="heading-display-lg mt-3">{title}</h1>
        <p className="body-regular mt-3 max-w-2xl text-foreground-secondary">{description}</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="border border-[var(--color-border)] bg-background-secondary p-6 lg:col-span-7">
          <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-4">
            <span className="label-kicker text-[10px] text-teal">Module Integration Boundary</span>
            <span className="font-mono text-[11px] text-muted">{integrationPhase}</span>
          </div>

          <p className="body-small mt-4 text-foreground-secondary">
            This module shell is mounted inside the authenticated workspace architecture and is ready for engine integration without modifying layout or routing boundaries.
          </p>

          <ul className="mt-5 space-y-2.5 border-t border-[var(--color-border)] pt-5">
            {plannedCapabilities.map((item) => (
              <li
                key={item}
                className="flex items-center gap-2.5 font-body text-xs text-foreground-secondary"
              >
                <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
                {item}
              </li>
            ))}
          </ul>
        </div>

        <div className="flex flex-col justify-between border border-[var(--color-border)] bg-background-secondary p-6 lg:col-span-5">
          <div>
            <span className="label-kicker text-[10px] text-muted">Active Workspace Context</span>
            {activeWorkspace ? (
              <div className="mt-4 space-y-2">
                <h2 className="heading-section text-lg">{activeWorkspace.name}</h2>
                <p className="body-small text-foreground-secondary">
                  {activeWorkspace.description || 'No workspace description provided.'}
                </p>
                <p className="pt-2 font-mono text-[11px] text-muted">
                  Graph status: <span className="text-amber">{activeWorkspace.graph_status}</span>
                </p>
              </div>
            ) : (
              <div className="mt-4 space-y-2">
                <p className="body-small text-foreground-secondary">
                  No active workspace selected yet. Create or select a workspace before connecting enterprise knowledge sources.
                </p>
              </div>
            )}
          </div>

          <div className="mt-6 border-t border-[var(--color-border)] pt-4">
            <Link
              to={ROUTES.USER.WORKSPACES}
              className="inline-flex items-center gap-2 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:text-amber"
            >
              Manage Workspaces
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
