import { ArrowRight, X } from 'lucide-react';
import type { GraphEdgeDto, GraphNodeDto } from '@/user/explorer/types/graph.types';

interface RelationshipInspectorProps {
  readonly edge: GraphEdgeDto;
  readonly sourceNode: GraphNodeDto | undefined;
  readonly targetNode: GraphNodeDto | undefined;
  readonly onSelectNode: (nodeId: string) => void;
  readonly onClose: () => void;
}

export function RelationshipInspector({
  edge,
  sourceNode,
  targetNode,
  onSelectNode,
  onClose,
}: RelationshipInspectorProps) {
  const metadataEntries = Object.entries(edge.metadata ?? {});

  return (
    <aside
      aria-label="Relationship inspection panel"
      data-testid="relationship-inspector"
      className="flex h-full flex-col border border-[var(--color-border)] bg-background-secondary"
    >
      <div className="flex items-start justify-between gap-2 border-b border-[var(--color-border)] px-4 py-3">
        <div>
          <span className="border border-amber px-1.5 py-0.5 font-mono text-[10px] uppercase tracking-[0.08em] text-amber">
            Relationship
          </span>
          <h2 className="mt-2 font-display text-lg font-bold text-foreground">
            {edge.relationship_type}
          </h2>
          <code className="font-mono text-[11px] text-muted">{edge.id}</code>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close relationship inspector"
          className="p-1 text-muted hover:text-foreground"
        >
          <X className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4">
        <section>
          <h3 className="label-kicker text-[10px]">Directed Flow</h3>
          <div className="mt-2 space-y-2">
            <button
              type="button"
              onClick={() => onSelectNode(edge.source)}
              className="w-full border border-[var(--color-border)] bg-background px-3 py-2 text-left hover:border-amber"
            >
              <span className="block font-mono text-[10px] uppercase text-muted">Source</span>
              <span className="mt-0.5 block font-body text-xs font-medium text-foreground">
                {sourceNode?.name ?? edge.source}
              </span>
            </button>

            <div className="flex items-center justify-center gap-2 py-0.5 font-mono text-[10px] uppercase text-amber">
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              <span>{edge.relationship_type}</span>
            </div>

            <button
              type="button"
              onClick={() => onSelectNode(edge.target)}
              className="w-full border border-[var(--color-border)] bg-background px-3 py-2 text-left hover:border-teal"
            >
              <span className="block font-mono text-[10px] uppercase text-muted">Target</span>
              <span className="mt-0.5 block font-body text-xs font-medium text-foreground">
                {targetNode?.name ?? edge.target}
              </span>
            </button>
          </div>
        </section>

        <section className="border-t border-[var(--color-border)] pt-4">
          <h3 className="label-kicker text-[10px]">Description</h3>
          <p className="mt-1.5 font-body text-xs leading-relaxed text-foreground-secondary">
            {edge.description || 'No relationship description recorded.'}
          </p>
        </section>

        {metadataEntries.length > 0 && (
          <section className="border-t border-[var(--color-border)] pt-4">
            <h3 className="label-kicker text-[10px]">Metadata</h3>
            <dl className="mt-2 divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background">
              {metadataEntries.map(([key, value]) => (
                <div key={key} className="flex items-center justify-between gap-3 px-2.5 py-1.5 font-mono text-[11px]">
                  <dt className="text-muted">{key}</dt>
                  <dd className="truncate text-foreground">{String(value)}</dd>
                </div>
              ))}
            </dl>
          </section>
        )}
      </div>
    </aside>
  );
}
