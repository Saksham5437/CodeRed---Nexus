import {
  Crosshair,
  Maximize2,
  PanelLeft,
  PanelRight,
  RotateCcw,
  ZoomIn,
  ZoomOut,
} from 'lucide-react';
import { GraphLayoutSelector } from '@/user/explorer/components/GraphLayoutSelector';
import { GraphSearch } from '@/user/explorer/components/GraphSearch';
import type { GraphLayoutName, GraphNodeDto } from '@/user/explorer/types/graph.types';

interface GraphToolbarProps {
  readonly workspaceId: string | null;
  readonly layoutName: GraphLayoutName;
  readonly onChangeLayout: (layout: GraphLayoutName) => void;
  readonly onSelectSearchNode: (node: GraphNodeDto) => void;
  readonly onZoomIn: () => void;
  readonly onZoomOut: () => void;
  readonly onFit: () => void;
  readonly onCenter: () => void;
  readonly onReset: () => void;
  readonly filtersOpen: boolean;
  readonly onToggleFilters: () => void;
  readonly inspectorOpen: boolean;
  readonly onToggleInspector: () => void;
}

export function GraphToolbar({
  workspaceId,
  layoutName,
  onChangeLayout,
  onSelectSearchNode,
  onZoomIn,
  onZoomOut,
  onFit,
  onCenter,
  onReset,
  filtersOpen,
  onToggleFilters,
  inspectorOpen,
  onToggleInspector,
}: GraphToolbarProps) {
  return (
    <div
      role="toolbar"
      aria-label="Graph workspace controls"
      className="flex flex-wrap items-center justify-between gap-3 border border-[var(--color-border)] bg-background-secondary px-3 py-2.5"
    >
      <div className="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          onClick={onToggleFilters}
          aria-pressed={filtersOpen}
          data-testid="toggle-filters-panel"
          className={`inline-flex items-center gap-1.5 border px-2.5 py-1.5 font-body text-[11px] uppercase tracking-[0.1em] transition-colors duration-fast ${
            filtersOpen
              ? 'border-amber text-amber'
              : 'border-[var(--color-border)] text-foreground-secondary hover:text-foreground'
          }`}
        >
          <PanelLeft className="h-3.5 w-3.5" aria-hidden="true" />
          <span className="hidden sm:inline">Entities & Filters</span>
        </button>

        <GraphSearch workspaceId={workspaceId} onSelectNode={onSelectSearchNode} />
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <GraphLayoutSelector value={layoutName} onChange={onChangeLayout} />

        <div className="flex items-center border border-[var(--color-border)] bg-background">
          <button
            type="button"
            onClick={onZoomIn}
            title="Zoom in"
            aria-label="Zoom in"
            className="p-1.5 text-foreground-secondary hover:text-amber"
          >
            <ZoomIn className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={onZoomOut}
            title="Zoom out"
            aria-label="Zoom out"
            className="border-l border-[var(--color-border)] p-1.5 text-foreground-secondary hover:text-amber"
          >
            <ZoomOut className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={onFit}
            title="Fit graph to screen"
            aria-label="Fit graph to screen"
            data-testid="graph-fit-btn"
            className="border-l border-[var(--color-border)] p-1.5 text-foreground-secondary hover:text-amber"
          >
            <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={onCenter}
            title="Center graph"
            aria-label="Center graph"
            className="border-l border-[var(--color-border)] p-1.5 text-foreground-secondary hover:text-amber"
          >
            <Crosshair className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={onReset}
            title="Reset overview"
            aria-label="Reset graph overview"
            data-testid="graph-reset-btn"
            className="border-l border-[var(--color-border)] p-1.5 text-foreground-secondary hover:text-amber"
          >
            <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>

        <button
          type="button"
          onClick={onToggleInspector}
          aria-pressed={inspectorOpen}
          data-testid="toggle-inspector-panel"
          className={`inline-flex items-center gap-1.5 border px-2.5 py-1.5 font-body text-[11px] uppercase tracking-[0.1em] transition-colors duration-fast ${
            inspectorOpen
              ? 'border-teal text-teal'
              : 'border-[var(--color-border)] text-foreground-secondary hover:text-foreground'
          }`}
        >
          <PanelRight className="h-3.5 w-3.5" aria-hidden="true" />
          <span className="hidden sm:inline">Inspector</span>
        </button>
      </div>
    </div>
  );
}
