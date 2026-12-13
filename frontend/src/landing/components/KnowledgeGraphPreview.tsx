import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';
import { ArrowUpRight } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useSectionReveal } from '@/landing/animations/useSectionReveal';

type EntityKind = 'Entity' | 'Table' | 'Field' | 'Service' | 'Rule';
type TraversalMode = 'all' | 'upstream' | 'downstream' | 'blast';

interface GraphNode {
  readonly id: string;
  readonly label: string;
  readonly kind: EntityKind;
  readonly domain: string;
  readonly description: string;
  readonly x: number;
  readonly y: number;
}

interface GraphEdge {
  readonly id: string;
  readonly source: string;
  readonly target: string;
  readonly relation: string;
}

const SAMPLE_NODES: readonly GraphNode[] = [
  {
    id: 'CUSTOMER',
    label: 'CUSTOMER',
    kind: 'Entity',
    domain: 'Core Domain',
    description: 'Primary enterprise customer domain entity referenced across billing and fulfillment.',
    x: 90,
    y: 160,
  },
  {
    id: 'CUSTOMER_TABLE',
    label: 'CUSTOMER_TABLE',
    kind: 'Table',
    domain: 'MySQL · CRM_DB',
    description: 'Canonical relational persistence table storing customer master records.',
    x: 265,
    y: 160,
  },
  {
    id: 'CUST_TIER_FIELD',
    label: 'CUST_TIER_FIELD',
    kind: 'Field',
    domain: 'Column · VARCHAR(16)',
    description: 'Classification attribute governing SLA priority and discount eligibility.',
    x: 265,
    y: 62,
  },
  {
    id: 'ORDER_SERVICE',
    label: 'ORDER_SERVICE',
    kind: 'Service',
    domain: 'Java · Checkout API',
    description: 'Reads CUSTOMER_TABLE to validate order eligibility and route fulfillment.',
    x: 455,
    y: 160,
  },
  {
    id: 'CREDIT_RULE_04',
    label: 'CREDIT_RULE_04',
    kind: 'Rule',
    domain: 'Policy Engine',
    description: 'Enforces credit exposure limits before authorizing enterprise settlement.',
    x: 455,
    y: 262,
  },
  {
    id: 'PAYMENT_MODULE',
    label: 'PAYMENT_MODULE',
    kind: 'Service',
    domain: 'COBOL / REST Bridge',
    description: 'Executes settlement transactions triggered by ORDER_SERVICE and CREDIT_RULE_04.',
    x: 645,
    y: 160,
  },
  {
    id: 'REPORTING_ENGINE',
    label: 'REPORTING_ENGINE',
    kind: 'Service',
    domain: 'Analytics Pipeline',
    description: 'Aggregates downstream payment events and customer revenue lineage.',
    x: 830,
    y: 160,
  },
];

const SAMPLE_EDGES: readonly GraphEdge[] = [
  { id: 'e1', source: 'CUSTOMER', target: 'CUSTOMER_TABLE', relation: 'PERSISTS_IN' },
  { id: 'e2', source: 'CUSTOMER_TABLE', target: 'CUST_TIER_FIELD', relation: 'CONTAINS_FIELD' },
  { id: 'e3', source: 'CUSTOMER_TABLE', target: 'ORDER_SERVICE', relation: 'READ_BY' },
  { id: 'e4', source: 'CUST_TIER_FIELD', target: 'ORDER_SERVICE', relation: 'GOVERNS' },
  { id: 'e5', source: 'ORDER_SERVICE', target: 'PAYMENT_MODULE', relation: 'INVOKES' },
  { id: 'e6', source: 'CREDIT_RULE_04', target: 'PAYMENT_MODULE', relation: 'CONSTRAINS' },
  { id: 'e7', source: 'PAYMENT_MODULE', target: 'REPORTING_ENGINE', relation: 'STREAMS_TO' },
];

function collectReachable(
  startId: string,
  direction: 'upstream' | 'downstream',
): Set<string> {
  const visited = new Set<string>();
  const queue = [startId];

  while (queue.length > 0) {
    const current = queue.shift()!;
    for (const edge of SAMPLE_EDGES) {
      const next =
        direction === 'downstream' && edge.source === current
          ? edge.target
          : direction === 'upstream' && edge.target === current
            ? edge.source
            : null;
      if (next && !visited.has(next)) {
        visited.add(next);
        queue.push(next);
      }
    }
  }
  return visited;
}

const KIND_ACCENT: Record<EntityKind, string> = {
  Entity: 'text-amber border-amber/60',
  Table: 'text-teal border-teal/70',
  Field: 'text-foreground-secondary border-[var(--color-border-strong)]',
  Service: 'text-foreground border-foreground/50',
  Rule: 'text-amber border-[var(--color-border-strong)]',
};

/**
 * SECTION 04 — KNOWLEDGE GRAPH INTELLIGENCE
 * Interactive enterprise lineage preview showing connected entities, traversal, and blast radius.
 */
export function KnowledgeGraphPreview() {
  const prefersReduced = usePrefersReducedMotion();
  const reveal = useSectionReveal(0.05);

  const [selectedId, setSelectedId] = useState<string>('ORDER_SERVICE');
  const [mode, setMode] = useState<TraversalMode>('all');

  const selectedNode = useMemo(
    () => SAMPLE_NODES.find((n) => n.id === selectedId) ?? SAMPLE_NODES[0]!,
    [selectedId],
  );

  const { upstreamIds, downstreamIds, activeNodeIds, activeEdgeIds } = useMemo(() => {
    const up = collectReachable(selectedNode.id, 'upstream');
    const down = collectReachable(selectedNode.id, 'downstream');

    const activeNodes = new Set<string>([selectedNode.id]);
    if (mode === 'all') {
      SAMPLE_NODES.forEach((n) => activeNodes.add(n.id));
    } else if (mode === 'upstream') {
      up.forEach((id) => activeNodes.add(id));
    } else {
      down.forEach((id) => activeNodes.add(id));
    }

    const activeEdges = new Set<string>();
    for (const edge of SAMPLE_EDGES) {
      if (mode === 'all') {
        activeEdges.add(edge.id);
      } else if (mode === 'upstream') {
        if (activeNodes.has(edge.source) && activeNodes.has(edge.target)) {
          activeEdges.add(edge.id);
        }
      } else {
        if (activeNodes.has(edge.source) && activeNodes.has(edge.target)) {
          activeEdges.add(edge.id);
        }
      }
    }

    return {
      upstreamIds: up,
      downstreamIds: down,
      activeNodeIds: activeNodes,
      activeEdgeIds: activeEdges,
    };
  }, [selectedNode.id, mode]);

  const directUpstream = SAMPLE_EDGES.filter((e) => e.target === selectedNode.id);
  const directDownstream = SAMPLE_EDGES.filter((e) => e.source === selectedNode.id);

  return (
    <section
      id="graph-intelligence"
      aria-labelledby="graph-intelligence-heading"
      className="border-t border-[var(--color-border)] bg-background-secondary py-28 md:py-36"
    >
      <div className="mx-auto max-w-[var(--layout-max-width)] px-6 md:px-10">
        <motion.div
          initial={reveal.initial}
          whileInView={reveal.whileInView}
          viewport={reveal.viewport}
          transition={reveal.transition}
          className="flex flex-col justify-between gap-8 border-b border-[var(--color-border)] pb-10 lg:flex-row lg:items-end"
        >
          <div className="max-w-2xl">
            <p className="label-kicker flex items-center gap-2.5 text-foreground-secondary">
              <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
              04 · Knowledge Graph Intelligence
            </p>
            <h2 id="graph-intelligence-heading" className="heading-display-lg mt-4">
              Trace every dependency before it breaks.
            </h2>
            <p className="body-regular mt-4 text-foreground-secondary">
              Select any entity below to inspect upstream sources, downstream consumers, and change blast radius across programs, tables, fields, and rules.
            </p>
          </div>

          {/* Traversal mode selector */}
          <div
            role="group"
            aria-label="Graph traversal mode"
            className="flex flex-wrap border border-[var(--color-border)] bg-background"
          >
            {(
              [
                ['all', 'Full Topology'],
                ['upstream', 'Upstream'],
                ['downstream', 'Downstream'],
                ['blast', 'Blast Radius'],
              ] as const
            ).map(([value, label]) => {
              const active = mode === value;
              return (
                <button
                  key={value}
                  type="button"
                  onClick={() => setMode(value)}
                  aria-pressed={active}
                  className={`px-3.5 py-2 font-body text-[11px] font-medium uppercase tracking-[0.1em] transition-colors duration-fast ${
                    active
                      ? 'bg-background-secondary text-amber'
                      : 'text-foreground-secondary hover:text-foreground'
                  }`}
                >
                  {label}
                </button>
              );
            })}
          </div>
        </motion.div>

        {/* Interactive Graph Canvas + Live Inspector */}
        <div className="mt-10 grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="border border-[var(--color-border)] bg-background p-4 sm:p-6 lg:col-span-8">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2 text-[11px] uppercase tracking-[0.12em] text-muted">
              <span>Live Lineage Preview · Click any node</span>
              <div className="flex items-center gap-4">
                <span className="flex items-center gap-1.5">
                  <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
                  Selected / Impact
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
                  Data Layer
                </span>
              </div>
            </div>

            <div className="w-full overflow-x-auto">
              <svg
                viewBox="0 0 920 320"
                className="h-auto min-w-[680px] w-full"
                role="img"
                aria-label="Interactive enterprise dependency graph connecting CUSTOMER, CUSTOMER_TABLE, ORDER_SERVICE, PAYMENT_MODULE, and REPORTING_ENGINE"
              >
                <defs>
                  <marker
                    id="kg-arrow"
                    viewBox="0 0 10 10"
                    refX="8"
                    refY="5"
                    markerWidth="5"
                    markerHeight="5"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#6C7378" />
                  </marker>
                  <marker
                    id="kg-arrow-active"
                    viewBox="0 0 10 10"
                    refX="8"
                    refY="5"
                    markerWidth="5"
                    markerHeight="5"
                    orient="auto-start-reverse"
                  >
                    <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#E8913C" />
                  </marker>
                </defs>

                {/* Directed edges */}
                {SAMPLE_EDGES.map((edge) => {
                  const source = SAMPLE_NODES.find((n) => n.id === edge.source)!;
                  const target = SAMPLE_NODES.find((n) => n.id === edge.target)!;
                  const isActive = activeEdgeIds.has(edge.id);

                  const dx = target.x - source.x;
                  const dy = target.y - source.y;
                  const length = Math.hypot(dx, dy) || 1;
                  const padStart = 58;
                  const padEnd = 62;
                  const x1 = source.x + (dx / length) * padStart;
                  const y1 = source.y + (dy / length) * (padStart * 0.42);
                  const x2 = target.x - (dx / length) * padEnd;
                  const y2 = target.y - (dy / length) * (padEnd * 0.42);

                  return (
                    <g key={edge.id} opacity={isActive ? 1 : 0.16}>
                      <line
                        x1={x1}
                        y1={y1}
                        x2={x2}
                        y2={y2}
                        stroke={isActive && mode !== 'all' ? '#E8913C' : '#6C7378'}
                        strokeWidth={isActive && mode !== 'all' ? 1.5 : 1}
                        strokeDasharray={isActive && !prefersReduced ? '4 4' : undefined}
                        markerEnd={
                          isActive && mode !== 'all' ? 'url(#kg-arrow-active)' : 'url(#kg-arrow)'
                        }
                      >
                        {isActive && !prefersReduced && (
                          <animate
                            attributeName="stroke-dashoffset"
                            from="16"
                            to="0"
                            dur="2.4s"
                            repeatCount="indefinite"
                          />
                        )}
                      </line>
                      <text
                        x={(x1 + x2) / 2}
                        y={(y1 + y2) / 2 - 7}
                        textAnchor="middle"
                        fill="#6C7378"
                        fontSize="8"
                        letterSpacing="0.08em"
                      >
                        {edge.relation}
                      </text>
                    </g>
                  );
                })}

                {/* Entity nodes */}
                {SAMPLE_NODES.map((node) => {
                  const isSelected = node.id === selectedNode.id;
                  const isActive = activeNodeIds.has(node.id);
                  const isDataKind = node.kind === 'Table' || node.kind === 'Field';
                  const strokeColor = isSelected
                    ? '#E8913C'
                    : isDataKind
                      ? '#2E6B72'
                      : 'rgba(237, 231, 220, 0.28)';

                  return (
                    <g
                      key={node.id}
                      transform={`translate(${node.x}, ${node.y})`}
                      onClick={() => setSelectedId(node.id)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault();
                          setSelectedId(node.id);
                        }
                      }}
                      role="button"
                      tabIndex={0}
                      aria-label={`Inspect ${node.label} (${node.kind})`}
                      aria-pressed={isSelected}
                      className="cursor-pointer focus:outline-none"
                      opacity={isActive ? 1 : 0.22}
                    >
                      <rect
                        x="-68"
                        y="-24"
                        width="136"
                        height="48"
                        rx={node.kind === 'Entity' ? 24 : node.kind === 'Rule' ? 0 : 3}
                        fill="#101317"
                        stroke={strokeColor}
                        strokeWidth={isSelected ? 1.5 : 1}
                        strokeDasharray={node.kind === 'Rule' ? '4 2' : undefined}
                      />
                      <circle
                        cx="-54"
                        cy="-10"
                        r="2.5"
                        fill={
                          isSelected || node.kind === 'Entity' || node.kind === 'Rule'
                            ? '#E8913C'
                            : '#2E6B72'
                        }
                      />
                      <text
                        x="-46"
                        y="-7"
                        fill="#9EA5A8"
                        fontSize="8"
                        letterSpacing="0.12em"
                      >
                        {node.kind.toUpperCase()}
                      </text>
                      <text
                        x="0"
                        y="11"
                        textAnchor="middle"
                        fill="#EDE7DC"
                        fontSize="10"
                        fontWeight="600"
                      >
                        {node.label}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>
          </div>

          {/* Node Inspector Panel */}
          <aside
            aria-label="Selected graph entity details"
            data-testid="graph-node-inspector"
            className="flex flex-col justify-between border border-[var(--color-border)] bg-background p-6 lg:col-span-4"
          >
            <div>
              <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-4">
                <span
                  className={`border px-2 py-0.5 font-mono text-[10px] uppercase tracking-[0.12em] ${KIND_ACCENT[selectedNode.kind]}`}
                >
                  {selectedNode.kind}
                </span>
                <span className="font-mono text-[11px] text-muted">{selectedNode.domain}</span>
              </div>

              <h3 className="heading-section mt-5 font-mono text-lg">{selectedNode.label}</h3>
              <p className="body-small mt-3 text-foreground-secondary">
                {selectedNode.description}
              </p>

              <div className="mt-6 grid grid-cols-2 gap-4 border-y border-[var(--color-border)] py-4">
                <div>
                  <span className="label-kicker text-[10px]">Upstream Nodes</span>
                  <p className="font-display mt-1 text-2xl font-bold text-teal">
                    {upstreamIds.size}
                  </p>
                </div>
                <div>
                  <span className="label-kicker text-[10px]">Downstream Impact</span>
                  <p className="font-display mt-1 text-2xl font-bold text-amber">
                    {downstreamIds.size}
                  </p>
                </div>
              </div>

              <div className="mt-5 space-y-4">
                <div>
                  <p className="label-kicker text-[10px]">Direct Upstream</p>
                  {directUpstream.length === 0 ? (
                    <p className="mt-1 font-mono text-xs text-muted">Origin entity (none)</p>
                  ) : (
                    <ul className="mt-1.5 space-y-1">
                      {directUpstream.map((edge) => (
                        <li key={edge.id} className="font-mono text-xs text-foreground-secondary">
                          <span className="text-teal">{edge.source}</span> · {edge.relation}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                <div>
                  <p className="label-kicker text-[10px]">Direct Downstream</p>
                  {directDownstream.length === 0 ? (
                    <p className="mt-1 font-mono text-xs text-muted">Terminal sink (none)</p>
                  ) : (
                    <ul className="mt-1.5 space-y-1">
                      {directDownstream.map((edge) => (
                        <li key={edge.id} className="font-mono text-xs text-foreground-secondary">
                          {edge.relation} → <span className="text-amber">{edge.target}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </div>

            <div className="mt-8 border-t border-[var(--color-border)] pt-5">
              <Link
                to={ROUTES.USER.EXPLORER}
                className="inline-flex w-full items-center justify-between border border-[var(--color-border-strong)] px-4 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
              >
                Explore Full Knowledge Graph
                <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </div>
          </aside>
        </div>
      </div>
    </section>
  );
}
