import { Link } from 'react-router-dom';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';

interface GraphEmptyStateProps {
  readonly mode: 'no-workspace' | 'unconfigured' | 'empty-graph';
  readonly errorDetail?: string;
  readonly onSeedDemo?: () => void;
  readonly isSeeding?: boolean;
}

export function GraphEmptyState({
  mode,
  errorDetail,
  onSeedDemo,
  isSeeding = false,
}: GraphEmptyStateProps) {
  if (mode === 'no-workspace') {
    return (
      <div
        data-testid="graph-empty-state"
        className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
      >
        <p className="label-kicker text-[10px] text-amber">Workspace Required</p>
        <h2 className="heading-section mt-3 text-xl">No active workspace selected.</h2>
        <p className="body-small mt-2 max-w-md text-foreground-secondary">
          Create or activate a workspace first to scope and explore enterprise knowledge graph entities.
        </p>
        <Link
          to={ROUTES.USER.WORKSPACES}
          className="mt-6 border border-foreground bg-foreground px-5 py-2.5 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background hover:border-amber"
        >
          Go to Workspaces
        </Link>
      </div>
    );
  }

  if (mode === 'unconfigured') {
    return (
      <div
        data-testid="graph-unconfigured-state"
        className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
      >
        <p className="label-kicker text-[10px] text-amber">Neo4j Connection Status</p>
        <h2 className="heading-section mt-3 text-xl">Neo4j graph engine is not connected.</h2>
        <p className="body-small mt-2 max-w-lg text-foreground-secondary">
          {errorDetail ||
            'Configure NEO4J_URI, NEO4J_USERNAME, and NEO4J_PASSWORD on the backend and start Neo4j to explore live graph relationships.'}
        </p>
      </div>
    );
  }

  return (
    <div
      data-testid="graph-empty-state"
      className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
    >
      <p className="label-kicker text-[10px] text-teal">Empty Knowledge Graph</p>
      <h2 className="heading-section mt-3 text-xl">No entities ingested in this workspace yet.</h2>
      <p className="body-small mt-2 max-w-lg text-foreground-secondary">
        This workspace currently has zero nodes in Neo4j. You can explicitly load the labelled Customer Management demonstration dataset to explore multi-level enterprise dependencies.
      </p>

      {onSeedDemo && (
        <div className="mt-6 w-full max-w-xs">
          <AuthButton
            type="button"
            onClick={onSeedDemo}
            isLoading={isSeeding}
            loadingLabel="Seeding demo graph..."
            data-testid="seed-demo-graph-btn"
          >
            Load Demonstration Graph
          </AuthButton>
        </div>
      )}
    </div>
  );
}
