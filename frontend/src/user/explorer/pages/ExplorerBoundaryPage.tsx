import { ModuleBoundaryPage } from '@/user/shared/ModuleBoundaryPage';

export function ExplorerBoundaryPage() {
  return (
    <ModuleBoundaryPage
      kicker="01 · Visual Graph Workspace"
      title="Knowledge Graph Explorer"
      description="Interactive multi-abstraction canvas for exploring enterprise programs, databases, tables, fields, and business rules."
      integrationPhase="Scheduled: Graph Engine Phase"
      plannedCapabilities={[
        'Cytoscape.js interactive multi-layer canvas',
        'Expandable program-to-table and table-to-field drilldowns',
        'Node inspection drawer with upstream/downstream metadata',
      ]}
    />
  );
}
