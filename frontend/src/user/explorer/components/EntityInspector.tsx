import { useState } from 'react';
import {
  ArrowDownRight,
  ArrowUpLeft,
  Check,
  Copy,
  Crosshair,
  GitBranch,
  Minimize2,
  PlusCircle,
  X,
} from 'lucide-react';
import type {
  GraphEdgeDto,
  GraphNodeDetailDto,
  GraphNodeDto,
} from '@/user/explorer/types/graph.types';
import { ENTITY_VISUAL_MAP } from '@/user/explorer/utils/graphTransformers';

interface EntityInspectorProps {
  readonly detail: GraphNodeDetailDto | undefined;
  readonly fallbackNode: GraphNodeDto | undefined;
  readonly isLoading: boolean;
  readonly isExpanding: boolean;
  readonly isTraversing: boolean;
  readonly traversalDepth: number;
  readonly onExpand: (nodeId: string, depth: number) => void;
  readonly onTraverse: (nodeId: string, direction: 'upstream' | 'downstream', depth: number) => void;
  readonly onFocusNode: (nodeId: string) => void;
  readonly onSelectConnectedNode: (nodeId: string) => void;
  readonly onSelectEdge: (edge: GraphEdgeDto) => void;
  readonly onCollapseOthers: (nodeId: string) => void;
  readonly onClose?: () => void;
}

export function EntityInspector({
  detail,
  fallbackNode,
  isLoading,
  isExpanding,
  isTraversing,
  traversalDepth,
  onExpand,
  onTraverse,
  onFocusNode,
  onSelectConnectedNode,
  onSelectEdge,
  onCollapseOthers,
  onClose,
}: EntityInspectorProps) {
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [expandDepth, setExpandDepth] = useState<number>(1);

  const node = detail?.node ?? fallbackNode;

  if (!node) {
    return (
      <aside
        aria-label="Entity inspection panel"
        data-testid="entity-inspector-empty"
        className="flex h-full flex-col justify-center border border-[var(--color-border)] bg-background-secondary p-6 text-center"
      >
        <p className="label-kicker text-[10px]">Inspector</p>
        <h2 className="mt-2 font-display text-base font-bold text-foreground">
          Select an entity or edge.
        </h2>
        <p className="mt-1.5 font-body text-xs text-foreground-secondary">
          Click any node or relationship in the graph to inspect metadata, expand hidden neighbors, or trace upstream and downstream dependencies.
        </p>
      </aside>
    );
  }

  const visual = ENTITY_VISUAL_MAP[node.entity_type];
  const nodeNameLookup = new Map<string, string>(
    (detail?.connected_nodes ?? []).map((item) => [item.id, item.name]),
  );

  const handleCopyId = async () => {
    try {
      await navigator.clipboard.writeText(node.id);
      setCopiedId(node.id);
      window.setTimeout(() => setCopiedId(null), 1800);
    } catch {
      setCopiedId(null);
    }
  };

  const metadataEntries = Object.entries(node.metadata ?? {});

  return (
    <aside
      aria-label="Entity inspection panel"
      data-testid="entity-inspector"
      className="flex h-full flex-col border border-[var(--color-border)] bg-background-secondary"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-2 border-b border-[var(--color-border)] px-4 py-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span
              className="border px-1.5 py-0.5 font-mono text-[10px] uppercase tracking-[0.08em]"
              style={{ borderColor: visual.borderColor, color: visual.borderColor }}
            >
              {node.entity_type}
            </span>
            <span className="font-mono text-[10px] text-muted">
              L{node.abstraction_level}
            </span>
            {node.is_demo && (
              <span className="font-mono text-[10px] uppercase text-amber">DEMO</span>
            )}
          </div>

          <h2 className="mt-1.5 truncate font-display text-lg font-bold text-foreground">
            {node.name}
          </h2>
          <div className="mt-1 flex items-center gap-2">
            <code className="truncate font-mono text-[11px] text-muted">{node.id}</code>
            <button
              type="button"
              onClick={() => void handleCopyId()}
              aria-label="Copy entity identifier"
              data-testid="copy-entity-id-button"
              className="inline-flex items-center gap-1 text-[10px] text-muted hover:text-amber"
            >
              {copiedId === node.id ? (
                <>
                  <Check className="h-3 w-3 text-teal" aria-hidden="true" />
                  <span className="text-teal">Copied</span>
                </>
              ) : (
                <>
                  <Copy className="h-3 w-3" aria-hidden="true" />
                  <span>Copy ID</span>
                </>
              )}
            </button>
          </div>
        </div>

        {onClose && (
          <button
            type="button"
            onClick={onClose}
            aria-label="Close inspector"
            className="p-1 text-muted hover:text-foreground"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        )}
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4">
        {/* Actions */}
        <section aria-label="Entity graph actions" className="space-y-2">
          <div className="flex items-center justify-between gap-2">
            <button
              type="button"
              disabled={isExpanding}
              onClick={() => onExpand(node.id, expandDepth)}
              data-testid="expand-node-button"
              className="inline-flex flex-1 items-center justify-center gap-1.5 border border-foreground bg-foreground px-3 py-2 font-body text-[11px] font-semibold uppercase tracking-[0.1em] text-background transition-colors hover:border-amber disabled:opacity-50"
            >
              <PlusCircle className="h-3.5 w-3.5" aria-hidden="true" />
              {isExpanding ? 'Expanding…' : 'Expand Connections'}
            </button>

            <select
              aria-label="Expansion depth"
              value={expandDepth}
              onChange={(e) => setExpandDepth(Number(e.target.value))}
              className="border border-[var(--color-border)] bg-background px-2 py-2 font-mono text-[11px] text-foreground focus:border-amber focus:outline-none"
            >
              <option value={1}>1 hop</option>
              <option value={2}>2 hops</option>
              <option value={3}>3 hops</option>
            </select>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              disabled={isTraversing}
              onClick={() => onTraverse(node.id, 'upstream', traversalDepth)}
              data-testid="view-upstream-button"
              className="inline-flex items-center justify-center gap-1.5 border border-[var(--color-border)] px-2.5 py-2 font-mono text-[10px] uppercase tracking-[0.06em] text-foreground-secondary hover:border-amber hover:text-amber disabled:opacity-50"
            >
              <ArrowUpLeft className="h-3.5 w-3.5" aria-hidden="true" />
              View Dependencies
            </button>

            <button
              type="button"
              disabled={isTraversing}
              onClick={() => onTraverse(node.id, 'downstream', traversalDepth)}
              data-testid="view-downstream-button"
              className="inline-flex items-center justify-center gap-1.5 border border-[var(--color-border)] px-2.5 py-2 font-mono text-[10px] uppercase tracking-[0.06em] text-foreground-secondary hover:border-teal hover:text-teal disabled:opacity-50"
            >
              <ArrowDownRight className="h-3.5 w-3.5" aria-hidden="true" />
              View Dependents
            </button>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => onFocusNode(node.id)}
              data-testid="focus-entity-button"
              className="inline-flex items-center justify-center gap-1.5 border border-[var(--color-border)] px-2.5 py-1.5 font-mono text-[10px] uppercase text-muted hover:text-foreground"
            >
              <Crosshair className="h-3 w-3" aria-hidden="true" />
              Focus Entity
            </button>

            <button
              type="button"
              onClick={() => onCollapseOthers(node.id)}
              data-testid="collapse-others-button"
              className="inline-flex items-center justify-center gap-1.5 border border-[var(--color-border)] px-2.5 py-1.5 font-mono text-[10px] uppercase text-muted hover:text-foreground"
            >
              <Minimize2 className="h-3 w-3" aria-hidden="true" />
              Isolate Node
            </button>
          </div>
        </section>

        {/* Description */}
        <section className="border-t border-[var(--color-border)] pt-4">
          <h3 className="label-kicker text-[10px]">Summary</h3>
          <p className="mt-1.5 font-body text-xs leading-relaxed text-foreground-secondary">
            {node.description || 'No description recorded for this entity.'}
          </p>

          <dl className="mt-3 grid grid-cols-2 gap-x-3 gap-y-2 border-t border-[var(--color-border)] pt-3 font-mono text-[11px]">
            <div>
              <dt className="text-[10px] uppercase text-muted">Application</dt>
              <dd className="text-foreground">{node.application ?? '—'}</dd>
            </div>
            <div>
              <dt className="text-[10px] uppercase text-muted">Module</dt>
              <dd className="text-foreground">{node.module ?? '—'}</dd>
            </div>
            <div>
              <dt className="text-[10px] uppercase text-muted">Database</dt>
              <dd className="text-foreground">{node.database_name ?? '—'}</dd>
            </div>
            <div>
              <dt className="text-[10px] uppercase text-muted">Source</dt>
              <dd className="truncate text-foreground">{node.source ?? '—'}</dd>
            </div>
            <div>
              <dt className="text-[10px] uppercase text-muted">Connected</dt>
              <dd className="text-amber">
                {detail ? `${detail.connected_count} entities` : isLoading ? 'Loading…' : '—'}
              </dd>
            </div>
            <div>
              <dt className="text-[10px] uppercase text-muted">Created</dt>
              <dd className="truncate text-foreground-secondary">
                {node.created_at ? node.created_at.slice(0, 10) : '—'}
              </dd>
            </div>
          </dl>
        </section>

        {/* Metadata */}
        {metadataEntries.length > 0 && (
          <section className="border-t border-[var(--color-border)] pt-4">
            <h3 className="label-kicker text-[10px]">Attributes</h3>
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

        {/* Incoming Relationships */}
        <section className="border-t border-[var(--color-border)] pt-4">
          <div className="flex items-center justify-between">
            <h3 className="label-kicker text-[10px]">Incoming Relationships</h3>
            <span className="font-mono text-[10px] text-muted">
              {detail?.incoming_relationships.length ?? 0}
            </span>
          </div>

          {isLoading && !detail ? (
            <p className="mt-2 font-mono text-[11px] text-muted">Querying Neo4j…</p>
          ) : detail && detail.incoming_relationships.length > 0 ? (
            <ul className="mt-2 space-y-1.5">
              {detail.incoming_relationships.map((edge) => {
                const sourceName = nodeNameLookup.get(edge.source) ?? edge.source;
                return (
                  <li
                    key={edge.id}
                    className="flex items-center justify-between gap-2 border border-[var(--color-border)] bg-background px-2.5 py-1.5"
                  >
                    <button
                      type="button"
                      onClick={() => onSelectConnectedNode(edge.source)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <span className="block truncate font-body text-xs text-foreground hover:text-amber">
                        {sourceName}
                      </span>
                      <span className="font-mono text-[10px] text-muted">
                        {edge.relationship_type} → this
                      </span>
                    </button>
                    <button
                      type="button"
                      onClick={() => onSelectEdge(edge)}
                      aria-label={`Inspect relationship ${edge.id}`}
                      className="text-muted hover:text-amber"
                    >
                      <GitBranch className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="mt-2 font-body text-xs text-muted">No incoming relationships.</p>
          )}
        </section>

        {/* Outgoing Relationships */}
        <section className="border-t border-[var(--color-border)] pt-4">
          <div className="flex items-center justify-between">
            <h3 className="label-kicker text-[10px]">Outgoing Relationships</h3>
            <span className="font-mono text-[10px] text-muted">
              {detail?.outgoing_relationships.length ?? 0}
            </span>
          </div>

          {detail && detail.outgoing_relationships.length > 0 ? (
            <ul className="mt-2 space-y-1.5">
              {detail.outgoing_relationships.map((edge) => {
                const targetName = nodeNameLookup.get(edge.target) ?? edge.target;
                return (
                  <li
                    key={edge.id}
                    className="flex items-center justify-between gap-2 border border-[var(--color-border)] bg-background px-2.5 py-1.5"
                  >
                    <button
                      type="button"
                      onClick={() => onSelectConnectedNode(edge.target)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <span className="block truncate font-body text-xs text-foreground hover:text-teal">
                        {targetName}
                      </span>
                      <span className="font-mono text-[10px] text-muted">
                        this → {edge.relationship_type}
                      </span>
                    </button>
                    <button
                      type="button"
                      onClick={() => onSelectEdge(edge)}
                      aria-label={`Inspect relationship ${edge.id}`}
                      className="text-muted hover:text-amber"
                    >
                      <GitBranch className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="mt-2 font-body text-xs text-muted">No outgoing relationships.</p>
          )}
        </section>
      </div>
    </aside>
  );
}
