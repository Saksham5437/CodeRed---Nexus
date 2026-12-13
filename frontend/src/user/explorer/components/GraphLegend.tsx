import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

export function GraphLegend() {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div
      data-testid="graph-legend"
      className="border border-[var(--color-border)] bg-background-secondary px-4 py-2.5"
    >
      <div className="flex items-center justify-between">
        <span className="label-kicker text-[10px]">Graph Legend</span>
        <button
          type="button"
          onClick={() => setCollapsed((prev) => !prev)}
          aria-expanded={!collapsed}
          className="inline-flex items-center gap-1 font-mono text-[10px] uppercase text-muted hover:text-amber"
        >
          {collapsed ? 'Show' : 'Hide'}
          {collapsed ? (
            <ChevronUp className="h-3 w-3" aria-hidden="true" />
          ) : (
            <ChevronDown className="h-3 w-3" aria-hidden="true" />
          )}
        </button>
      </div>

      {!collapsed && (
        <div className="mt-2.5 flex flex-wrap items-center gap-x-6 gap-y-2 border-t border-[var(--color-border)] pt-2.5 text-[11px] text-foreground-secondary">
          <span className="flex items-center gap-2">
            <span className="h-2.5 w-2.5 border border-amber" aria-hidden="true" />
            Application / API / Rule (Amber)
          </span>
          <span className="flex items-center gap-2">
            <span className="h-2.5 w-2.5 border border-teal" aria-hidden="true" />
            Database / Table / Field (Teal)
          </span>
          <span className="flex items-center gap-2">
            <span className="h-2.5 w-2.5 border border-foreground" aria-hidden="true" />
            Module / Service / Program / Report
          </span>
          <span className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-amber" aria-hidden="true" />
            Selected / Highlighted Dependency
          </span>
          <span className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-teal" aria-hidden="true" />
            Newly Expanded Neighbor
          </span>
        </div>
      )}
    </div>
  );
}
