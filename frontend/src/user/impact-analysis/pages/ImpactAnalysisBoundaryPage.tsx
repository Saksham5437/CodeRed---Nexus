import { ModuleBoundaryPage } from '@/user/shared/ModuleBoundaryPage';

export function ImpactAnalysisBoundaryPage() {
  return (
    <ModuleBoundaryPage
      kicker="03 · Change Intelligence"
      title="Impact & Blast-Radius Analysis"
      description="Evaluate upstream dependencies and downstream consumer impact prior to schema, program, or rule modifications."
      integrationPhase="Scheduled: Impact Engine Phase"
      plannedCapabilities={[
        'Multi-hop upstream and downstream dependency traversal',
        'Affected program, table, and business-rule blast-radius scoring',
        'Exportable impact verification reports per workspace',
      ]}
    />
  );
}
