import { AuthMessage } from '@/auth/components/AuthMessage';
import { EmptyState } from '@/user/shared/EmptyState';
import { CreateWorkspaceForm } from '@/user/workspaces/components/CreateWorkspaceForm';
import { WorkspaceCard } from '@/user/workspaces/components/WorkspaceCard';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

export function WorkspacesPage() {
  const { data, isLoading, isError, error } = useWorkspacesQuery();
  const workspaces = data?.items ?? [];

  return (
    <div className="space-y-8" data-testid="workspaces-page">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-amber">
          <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
          Workspace Management
        </p>
        <h1 className="heading-display-lg mt-3">Authorized Workspaces</h1>
        <p className="body-regular mt-2 max-w-2xl text-foreground-secondary">
          Create, rename, switch, and organize isolated enterprise graph workspaces. Only workspaces owned by your account are accessible here.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="lg:col-span-4">
          <CreateWorkspaceForm />
        </div>

        <div className="space-y-4 lg:col-span-8">
          {isLoading && (
            <div className="border border-[var(--color-border)] bg-background-secondary p-8 font-mono text-xs text-muted">
              Loading authorized workspaces...
            </div>
          )}

          {isError && (
            <AuthMessage variant="error" title="Failed to load workspaces">
              {error instanceof Error ? error.message : 'Unable to retrieve workspaces.'}
            </AuthMessage>
          )}

          {!isLoading && !isError && workspaces.length === 0 && (
            <EmptyState
              kicker="No Workspaces"
              title="Nothing connected yet."
              description="Use the creation form to initialize your first workspace before connecting enterprise systems."
            />
          )}

          {workspaces.map((ws) => (
            <WorkspaceCard key={ws.id} workspace={ws} />
          ))}
        </div>
      </div>
    </div>
  );
}
