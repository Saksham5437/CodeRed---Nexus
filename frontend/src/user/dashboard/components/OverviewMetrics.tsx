import type { DashboardMetricsDto } from '@/user/types/user.types';

interface OverviewMetricsProps {
  readonly metrics: DashboardMetricsDto;
}

export function OverviewMetrics({ metrics }: OverviewMetricsProps) {
  const items = [
    {
      label: 'Total Graph Entities',
      value: metrics.total_entities !== null ? String(metrics.total_entities) : '—',
      note: metrics.graph_connected ? 'Indexed in Neo4j' : 'No graph connected',
      accent: 'text-foreground',
    },
    {
      label: 'Total Relationships',
      value:
        metrics.total_relationships !== null ? String(metrics.total_relationships) : '—',
      note: metrics.graph_connected ? 'Directed edges' : 'Awaiting ingestion',
      accent: 'text-foreground',
    },
    {
      label: 'Connected Data Sources',
      value: String(metrics.connected_data_sources),
      note:
        metrics.connected_data_sources > 0
          ? 'Active schemas'
          : 'No data sources attached',
      accent: 'text-teal',
    },
    {
      label: 'Recent Explorations',
      value: String(metrics.recent_explorations),
      note: 'Recorded workspace events',
      accent: 'text-amber',
    },
  ] as const;

  return (
    <section aria-label="Workspace overview metrics" data-testid="overview-metrics">
      <div className="grid grid-cols-1 divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background-secondary sm:grid-cols-2 sm:divide-x sm:divide-y-0 lg:grid-cols-4">
        {items.map((item) => (
          <div key={item.label} className="p-5 sm:p-6">
            <p className="label-kicker text-[10px]">{item.label}</p>
            <p className={`font-display mt-3 text-3xl font-bold ${item.accent}`}>
              {item.value}
            </p>
            <p className="mt-1.5 font-mono text-[11px] text-muted">{item.note}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
