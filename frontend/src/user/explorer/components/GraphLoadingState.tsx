export function GraphLoadingState() {
  return (
    <div
      data-testid="graph-loading-state"
      className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
    >
      <p className="font-mono text-xs uppercase tracking-[0.14em] text-amber">
        Querying Neo4j Knowledge Graph...
      </p>
      <p className="body-small mt-2 text-muted">
        Loading scoped entities and relationship paths.
      </p>
    </div>
  );
}
