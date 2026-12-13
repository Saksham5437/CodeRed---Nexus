import { ModuleBoundaryPage } from '@/user/shared/ModuleBoundaryPage';

export function AssistantBoundaryPage() {
  return (
    <ModuleBoundaryPage
      kicker="02 · Natural Language Intelligence"
      title="AI Knowledge Assistant"
      description="Ask natural-language architectural questions backed by parameterized Neo4j queries and cited relationship paths."
      integrationPhase="Scheduled: AI Intelligence Phase"
      plannedCapabilities={[
        'Natural-language to parameterized Cypher translation',
        'Graph-grounded citations referencing verified node and edge IDs',
        'Conversation persistence tied to active workspace context',
      ]}
    />
  );
}
