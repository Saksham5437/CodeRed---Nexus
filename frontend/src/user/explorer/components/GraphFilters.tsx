import { RotateCcw, X } from 'lucide-react';
import {
  ALL_ENTITY_TYPES,
  ALL_RELATIONSHIP_TYPES,
  type EntityType,
  type GraphFilterState,
  type GraphStatisticsDto,
  type RelationshipType,
  type TraversalDirection,
} from '@/user/explorer/types/graph.types';
import { ENTITY_VISUAL_MAP } from '@/user/explorer/utils/graphTransformers';

interface GraphFiltersProps {
  readonly filters: GraphFilterState;
  readonly hasActiveFilters: boolean;
  readonly statistics: GraphStatisticsDto | undefined;
  readonly onToggleEntityType: (entityType: EntityType) => void;
  readonly onToggleRelationshipType: (relationshipType: RelationshipType) => void;
  readonly onChangeApplication: (application: string) => void;
  readonly onChangeModule: (module: string) => void;
  readonly onChangeDatabase: (database: string) => void;
  readonly onChangeDirection: (direction: TraversalDirection) => void;
  readonly onChangeDepth: (depth: number) => void;
  readonly onClearAll: () => void;
  readonly onCloseMobile?: () => void;
}

export function GraphFilters({
  filters,
  hasActiveFilters,
  statistics,
  onToggleEntityType,
  onToggleRelationshipType,
  onChangeApplication,
  onChangeModule,
  onChangeDatabase,
  onChangeDirection,
  onChangeDepth,
  onClearAll,
  onCloseMobile,
}: GraphFiltersProps) {
  return (
    <aside
      aria-label="Entity and relationship filters"
      data-testid="graph-filters-panel"
      className="flex h-full flex-col border border-[var(--color-border)] bg-background-secondary"
    >
      <div className="flex items-center justify-between border-b border-[var(--color-border)] px-4 py-3">
        <div>
          <p className="label-kicker text-[10px]">Scope & Filters</p>
          <p className="mt-0.5 font-mono text-[10px] text-muted">
            {statistics
              ? `${statistics.total_nodes} nodes · ${statistics.total_relationships} edges`
              : 'Configure active graph slice'}
          </p>
        </div>

        <div className="flex items-center gap-2">
          {hasActiveFilters && (
            <button
              type="button"
              onClick={onClearAll}
              data-testid="clear-all-filters-button"
              className="inline-flex items-center gap-1 border border-amber/60 px-2 py-1 font-mono text-[10px] uppercase tracking-[0.08em] text-amber hover:border-amber"
            >
              <RotateCcw className="h-3 w-3" aria-hidden="true" />
              Clear
            </button>
          )}
          {onCloseMobile && (
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close filters panel"
              className="p-1 text-muted hover:text-foreground lg:hidden"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          )}
        </div>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4">
        {/* Traversal Direction & Depth */}
        <section>
          <h2 className="label-kicker text-[10px]">Direction & Depth</h2>
          <div className="mt-2 grid grid-cols-3 border border-[var(--color-border)]">
            {(['all', 'upstream', 'downstream'] as const).map((dir) => {
              const active = filters.direction === dir;
              return (
                <button
                  key={dir}
                  type="button"
                  onClick={() => onChangeDirection(dir)}
                  aria-pressed={active}
                  data-testid={`filter-direction-${dir}`}
                  className={`py-1.5 font-mono text-[10px] uppercase tracking-[0.06em] transition-colors ${
                    active
                      ? 'bg-background text-amber'
                      : 'text-foreground-secondary hover:text-foreground'
                  }`}
                >
                  {dir}
                </button>
              );
            })}
          </div>

          <div className="mt-3 flex items-center justify-between">
            <label htmlFor="graph-depth-range" className="font-mono text-[10px] uppercase text-muted">
              Max Traversal Depth
            </label>
            <span className="font-mono text-xs text-amber">{filters.depth} hop(s)</span>
          </div>
          <input
            id="graph-depth-range"
            type="range"
            min={1}
            max={5}
            step={1}
            value={filters.depth}
            onChange={(e) => onChangeDepth(Number(e.target.value))}
            className="mt-1.5 w-full accent-[#E8913C]"
          />
        </section>

        {/* System Scoping (Application, Module, Database) */}
        <section className="space-y-2.5 border-t border-[var(--color-border)] pt-4">
          <h2 className="label-kicker text-[10px]">Domain Scope</h2>

          <div>
            <label htmlFor="filter-application" className="block font-mono text-[10px] uppercase text-muted">
              Application
            </label>
            <select
              id="filter-application"
              value={filters.application}
              onChange={(e) => onChangeApplication(e.target.value)}
              className="mt-1 w-full border border-[var(--color-border)] bg-background px-2.5 py-1.5 font-body text-xs text-foreground focus:border-amber focus:outline-none"
            >
              <option value="">All Applications</option>
              {(statistics?.applications ?? []).map((appName) => (
                <option key={appName} value={appName}>
                  {appName}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="filter-module" className="block font-mono text-[10px] uppercase text-muted">
              Module
            </label>
            <select
              id="filter-module"
              value={filters.module}
              onChange={(e) => onChangeModule(e.target.value)}
              className="mt-1 w-full border border-[var(--color-border)] bg-background px-2.5 py-1.5 font-body text-xs text-foreground focus:border-amber focus:outline-none"
            >
              <option value="">All Modules</option>
              {(statistics?.modules ?? []).map((modName) => (
                <option key={modName} value={modName}>
                  {modName}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="filter-database" className="block font-mono text-[10px] uppercase text-muted">
              Database
            </label>
            <select
              id="filter-database"
              value={filters.databaseName}
              onChange={(e) => onChangeDatabase(e.target.value)}
              className="mt-1 w-full border border-[var(--color-border)] bg-background px-2.5 py-1.5 font-body text-xs text-foreground focus:border-amber focus:outline-none"
            >
              <option value="">All Databases</option>
              {(statistics?.databases ?? []).map((dbName) => (
                <option key={dbName} value={dbName}>
                  {dbName}
                </option>
              ))}
            </select>
          </div>
        </section>

        {/* Entity Types */}
        <section className="border-t border-[var(--color-border)] pt-4">
          <h2 className="label-kicker text-[10px]">Entity Types</h2>
          <div className="mt-2.5 space-y-1">
            {ALL_ENTITY_TYPES.map((entityType) => {
              const checked = filters.entityTypes.includes(entityType);
              const count = statistics?.entity_type_counts[entityType] ?? 0;
              const visual = ENTITY_VISUAL_MAP[entityType];
              return (
                <button
                  key={entityType}
                  type="button"
                  onClick={() => onToggleEntityType(entityType)}
                  aria-pressed={checked}
                  data-testid={`filter-entity-${entityType}`}
                  className={`flex w-full items-center justify-between border px-2.5 py-1.5 text-left transition-colors ${
                    checked
                      ? 'border-amber bg-background text-foreground'
                      : 'border-transparent text-foreground-secondary hover:border-[var(--color-border)] hover:text-foreground'
                  }`}
                >
                  <span className="flex items-center gap-2 font-body text-xs">
                    <span
                      className="h-2 w-2 border"
                      style={{ borderColor: visual.borderColor }}
                      aria-hidden="true"
                    />
                    <span>{entityType}</span>
                  </span>
                  <span className="font-mono text-[10px] text-muted">{count}</span>
                </button>
              );
            })}
          </div>
        </section>

        {/* Relationship Types */}
        <section className="border-t border-[var(--color-border)] pt-4">
          <h2 className="label-kicker text-[10px]">Relationship Types</h2>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {ALL_RELATIONSHIP_TYPES.map((relType) => {
              const checked = filters.relationshipTypes.includes(relType);
              const count = statistics?.relationship_type_counts[relType] ?? 0;
              return (
                <button
                  key={relType}
                  type="button"
                  onClick={() => onToggleRelationshipType(relType)}
                  aria-pressed={checked}
                  data-testid={`filter-rel-${relType}`}
                  className={`border px-2 py-1 font-mono text-[10px] transition-colors ${
                    checked
                      ? 'border-teal bg-background text-foreground'
                      : 'border-[var(--color-border)] text-muted hover:text-foreground'
                  }`}
                >
                  {relType}
                  {count > 0 ? ` (${count})` : ''}
                </button>
              );
            })}
          </div>
        </section>
      </div>
    </aside>
  );
}
