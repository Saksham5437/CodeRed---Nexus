import { Link } from 'react-router-dom';
import { ChevronRight } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import {
  ABSTRACTION_LEVELS,
  type AbstractionLevel,
} from '@/user/explorer/types/graph.types';

interface GraphBreadcrumbsProps {
  readonly workspaceName: string | null;
  readonly isDemoDataset: boolean;
  readonly totalNodes: number;
  readonly totalEdges: number;
  readonly abstractionLevel: AbstractionLevel;
  readonly onChangeLevel: (level: AbstractionLevel) => void;
}

export function GraphBreadcrumbs({
  workspaceName,
  isDemoDataset,
  totalNodes,
  totalEdges,
  abstractionLevel,
  onChangeLevel,
}: GraphBreadcrumbsProps) {
  return (
    <div className="flex flex-col justify-between gap-4 border-b border-[var(--color-border)] pb-4 lg:flex-row lg:items-center">
      <div>
        <nav
          aria-label="Explorer breadcrumb"
          className="flex flex-wrap items-center gap-1.5 font-mono text-[10px] uppercase tracking-[0.12em] text-muted"
        >
          <Link to={ROUTES.USER.DASHBOARD} className="hover:text-amber">
            Workspace
          </Link>
          <ChevronRight className="h-3 w-3" aria-hidden="true" />
          <span className="text-foreground-secondary">
            {workspaceName ?? 'Unselected'}
          </span>
          <ChevronRight className="h-3 w-3" aria-hidden="true" />
          <span className="text-amber">Knowledge Explorer</span>
        </nav>

        <div className="mt-2 flex flex-wrap items-center gap-3">
          <h1 className="font-display text-xl font-bold tracking-tight text-foreground sm:text-2xl">
            {workspaceName ? `${workspaceName} · Graph` : 'Knowledge Graph Explorer'}
          </h1>

          {isDemoDataset && (
            <span
              data-testid="demo-dataset-badge"
              className="border border-amber/60 px-2 py-0.5 font-mono text-[10px] uppercase tracking-[0.12em] text-amber"
            >
              Demo Dataset
            </span>
          )}

          {totalNodes > 0 && (
            <span className="font-mono text-[11px] text-muted">
              {totalNodes} entities · {totalEdges} relationships
            </span>
          )}
        </div>
      </div>

      {/* Abstraction Level Switcher (L1..L5) */}
      <div
        role="group"
        aria-label="Abstraction levels"
        data-testid="abstraction-level-selector"
        className="flex flex-wrap border border-[var(--color-border)] bg-background-secondary"
      >
        {ABSTRACTION_LEVELS.map((item) => {
          const active = abstractionLevel === item.level;
          return (
            <button
              key={item.level}
              type="button"
              onClick={() => onChangeLevel(item.level)}
              title={item.label}
              aria-pressed={active}
              data-testid={`level-btn-${item.level}`}
              className={`px-3 py-1.5 font-mono text-[11px] transition-colors duration-fast ${
                active
                  ? 'bg-background text-amber font-semibold'
                  : 'text-foreground-secondary hover:text-foreground'
              }`}
            >
              <span>{item.shortLabel}</span>
              <span className="hidden xl:inline"> · {item.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
