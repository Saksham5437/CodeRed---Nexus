import { GRAPH_LAYOUT_OPTIONS } from '@/user/explorer/utils/graphLayouts';
import type { GraphLayoutName } from '@/user/explorer/types/graph.types';

interface GraphLayoutSelectorProps {
  readonly value: GraphLayoutName;
  readonly onChange: (layout: GraphLayoutName) => void;
}

export function GraphLayoutSelector({ value, onChange }: GraphLayoutSelectorProps) {
  return (
    <label className="inline-flex items-center gap-2 border border-[var(--color-border)] bg-background px-2.5 py-1.5 text-xs">
      <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-muted">
        Layout
      </span>
      <select
        aria-label="Graph layout"
        data-testid="graph-layout-select"
        value={value}
        onChange={(e) => onChange(e.target.value as GraphLayoutName)}
        className="bg-transparent font-body text-xs text-foreground focus:outline-none"
      >
        {GRAPH_LAYOUT_OPTIONS.map((option) => (
          <option
            key={option.id}
            value={option.id}
            className="bg-background-secondary text-foreground"
          >
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
