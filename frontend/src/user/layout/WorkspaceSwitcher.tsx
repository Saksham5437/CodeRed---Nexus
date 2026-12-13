import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Check, ChevronsUpDown, FolderKanban, Plus } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useUserUiStore } from '@/user/shared/userUiStore';
import {
  useActivateWorkspaceMutation,
  useWorkspacesQuery,
} from '@/user/workspaces/hooks/useWorkspaces';

interface WorkspaceSwitcherProps {
  readonly collapsed: boolean;
}

export function WorkspaceSwitcher({ collapsed }: WorkspaceSwitcherProps) {
  const [open, setOpen] = useState(false);
  const setMobileNavOpen = useUserUiStore((state) => state.setMobileNavOpen);
  const { data, isLoading } = useWorkspacesQuery();
  const activateMutation = useActivateWorkspaceMutation();

  const workspaces = data?.items ?? [];
  const activeWorkspace =
    workspaces.find((ws) => ws.is_active_context) ?? workspaces[0] ?? null;

  if (collapsed) {
    return (
      <div className="px-2 py-3">
        <Link
          to={ROUTES.USER.WORKSPACES}
          title={activeWorkspace ? `Workspace: ${activeWorkspace.name}` : 'Manage workspaces'}
          aria-label={
            activeWorkspace ? `Workspace: ${activeWorkspace.name}` : 'Manage workspaces'
          }
          className="flex h-10 w-full items-center justify-center border border-[var(--color-border)] bg-background text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
        >
          <FolderKanban className="h-4 w-4" aria-hidden="true" />
        </Link>
      </div>
    );
  }

  return (
    <div className="relative border-b border-[var(--color-border)] px-4 py-3.5">
      <p className="label-kicker mb-2 text-[10px]">Workspace</p>

      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        aria-haspopup="listbox"
        data-testid="workspace-switcher-trigger"
        className="flex w-full items-center justify-between gap-2 border border-[var(--color-border-strong)] bg-background px-3 py-2 text-left transition-colors duration-fast hover:border-amber focus:outline-none focus-visible:border-amber"
      >
        <div className="min-w-0">
          <p className="truncate font-body text-xs font-medium text-foreground">
            {isLoading
              ? 'Loading...'
              : activeWorkspace
                ? activeWorkspace.name
                : 'No workspace selected'}
          </p>
          <p className="mt-0.5 flex items-center gap-1.5 font-mono text-[10px] text-muted">
            <span
              aria-hidden="true"
              className={`h-1.5 w-1.5 rounded-full ${
                activeWorkspace?.graph_status === 'connected' ? 'bg-teal' : 'bg-amber'
              }`}
            />
            {activeWorkspace ? activeWorkspace.graph_status : 'Create one to begin'}
          </p>
        </div>
        <ChevronsUpDown className="h-3.5 w-3.5 shrink-0 text-muted" aria-hidden="true" />
      </button>

      {open && (
        <div
          role="listbox"
          aria-label="Available workspaces"
          data-testid="workspace-switcher-menu"
          className="absolute inset-x-4 top-[calc(100%-6px)] z-40 border border-[var(--color-border-strong)] bg-background-secondary"
        >
          {workspaces.length === 0 ? (
            <div className="p-3 text-xs text-muted">No authorized workspaces yet.</div>
          ) : (
            <ul className="max-h-48 divide-y divide-[var(--color-border)] overflow-y-auto">
              {workspaces.map((ws) => {
                const isActive = ws.id === activeWorkspace?.id;
                return (
                  <li key={ws.id}>
                    <button
                      type="button"
                      role="option"
                      aria-selected={isActive}
                      onClick={() => {
                        setOpen(false);
                        if (!isActive) {
                          activateMutation.mutate(ws.id);
                        }
                      }}
                      className="flex w-full items-center justify-between gap-2 px-3 py-2.5 text-left transition-colors duration-fast hover:bg-background"
                    >
                      <span
                        className={`truncate font-body text-xs ${
                          isActive ? 'font-semibold text-amber' : 'text-foreground-secondary'
                        }`}
                      >
                        {ws.name}
                      </span>
                      {isActive && <Check className="h-3.5 w-3.5 shrink-0 text-amber" />}
                    </button>
                  </li>
                );
              })}
            </ul>
          )}

          <Link
            to={ROUTES.USER.WORKSPACES}
            onClick={() => {
              setOpen(false);
              setMobileNavOpen(false);
            }}
            className="flex items-center gap-2 border-t border-[var(--color-border)] px-3 py-2.5 font-body text-[11px] uppercase tracking-[0.1em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
          >
            <Plus className="h-3.5 w-3.5" aria-hidden="true" />
            Manage workspaces
          </Link>
        </div>
      )}
    </div>
  );
}
