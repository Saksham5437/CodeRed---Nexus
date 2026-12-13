import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Search, X } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useGlobalSearchQuery } from '@/user/search/hooks/useGlobalSearch';
import { useUserUiStore } from '@/user/shared/userUiStore';
import type { SearchScope } from '@/user/types/user.types';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

const SCOPES: readonly { value: SearchScope; label: string }[] = [
  { value: 'all', label: 'All' },
  { value: 'workspaces', label: 'Workspaces' },
  { value: 'programs', label: 'Programs' },
  { value: 'tables', label: 'Tables' },
  { value: 'fields', label: 'Fields' },
  { value: 'rules', label: 'Rules' },
  { value: 'entities', label: 'Entities' },
];

export function GlobalSearchModal() {
  const navigate = useNavigate();
  const open = useUserUiStore((state) => state.searchModalOpen);
  const setOpen = useUserUiStore((state) => state.setSearchModalOpen);
  const recentSearches = useUserUiStore((state) => state.recentSearches);
  const recordSearchTerm = useUserUiStore((state) => state.recordSearchTerm);

  const [query, setQuery] = useState('');
  const [scope, setScope] = useState<SearchScope>('all');

  const { data: workspaceData } = useWorkspacesQuery();
  const activeWorkspaceId = workspaceData?.active_workspace_id ?? null;

  const { data, isLoading, isError } = useGlobalSearchQuery(query, scope, activeWorkspaceId);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        setOpen(!open);
      } else if (event.key === 'Escape' && open) {
        setOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [open, setOpen]);

  if (!open) {
    return null;
  }

  const handleOpenSearchPage = () => {
    const trimmed = query.trim();
    if (trimmed) {
      recordSearchTerm(trimmed);
    }
    setOpen(false);
    navigate(`${ROUTES.USER.SEARCH}${trimmed ? `?q=${encodeURIComponent(trimmed)}` : ''}`);
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Global workspace and entity search"
      data-testid="global-search-modal"
      className="fixed inset-0 z-50 flex items-start justify-center bg-background/80 px-4 pt-20 backdrop-blur-[4px]"
    >
      <div className="w-full max-w-2xl border border-[var(--color-border-strong)] bg-background-secondary">
        <div className="flex items-center gap-3 border-b border-[var(--color-border)] px-4 py-3">
          <Search className="h-4 w-4 text-amber" aria-hidden="true" />
          <input
            type="search"
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && query.trim()) {
                recordSearchTerm(query);
              }
            }}
            placeholder="Search programs, tables, fields, business rules, or workspaces..."
            aria-label="Global search input"
            className="w-full bg-transparent font-body text-sm text-foreground placeholder:text-muted focus:outline-none"
          />
          <button
            type="button"
            onClick={() => setOpen(false)}
            aria-label="Close global search"
            className="p-1 text-muted transition-colors duration-fast hover:text-amber"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        {/* Scope selector */}
        <div className="flex flex-wrap gap-1.5 border-b border-[var(--color-border)] px-4 py-2.5">
          {SCOPES.map((item) => {
            const active = scope === item.value;
            return (
              <button
                key={item.value}
                type="button"
                onClick={() => setScope(item.value)}
                className={`border px-2.5 py-1 font-body text-[10px] uppercase tracking-[0.1em] transition-colors duration-fast ${
                  active
                    ? 'border-amber text-amber'
                    : 'border-[var(--color-border)] text-foreground-secondary hover:text-foreground'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </div>

        <div className="max-h-[340px] overflow-y-auto p-4">
          {!query.trim() && (
            <div className="space-y-4">
              {recentSearches.length > 0 ? (
                <div>
                  <p className="label-kicker text-[10px]">Recent Searches</p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {recentSearches.map((term) => (
                      <button
                        key={term}
                        type="button"
                        onClick={() => setQuery(term)}
                        className="border border-[var(--color-border)] bg-background px-3 py-1 font-mono text-xs text-foreground-secondary hover:border-amber hover:text-amber"
                      >
                        {term}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <p className="body-small text-muted">
                  Type a keyword to search authorized workspaces. Graph entity indexing activates once Neo4j sources are connected.
                </p>
              )}
            </div>
          )}

          {query.trim() && isLoading && (
            <p className="font-mono text-xs text-muted">Searching authorized records...</p>
          )}

          {query.trim() && isError && (
            <p className="font-body text-xs text-[var(--color-status-error)]">
              Search request failed.
            </p>
          )}

          {query.trim() && data && (
            <div className="space-y-3">
              {!data.graph_connected && (
                <p className="border border-[var(--color-border)] bg-background px-3 py-2 font-mono text-[11px] text-muted">
                  Graph entity index offline — showing authorized workspace matches only.
                </p>
              )}

              {data.items.length === 0 ? (
                <p className="py-4 text-center font-body text-xs text-foreground-secondary">
                  No matching records found for &ldquo;{data.query}&rdquo;.
                </p>
              ) : (
                <ul className="divide-y divide-[var(--color-border)] border border-[var(--color-border)]">
                  {data.items.map((item) => (
                    <li key={item.id}>
                      <button
                        type="button"
                        onClick={() => {
                          recordSearchTerm(query);
                          setOpen(false);
                          navigate(item.target_path);
                        }}
                        className="flex w-full items-center justify-between bg-background px-4 py-3 text-left transition-colors duration-fast hover:bg-background-secondary"
                      >
                        <div>
                          <p className="font-body text-xs font-medium text-foreground">
                            {item.title}
                          </p>
                          <p className="mt-0.5 font-body text-[11px] text-muted">
                            {item.category.toUpperCase()} · {item.subtitle}
                          </p>
                        </div>
                        <ArrowRight className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </div>

        <div className="flex items-center justify-between border-t border-[var(--color-border)] px-4 py-2.5 text-[11px]">
          <span className="font-mono text-muted">ESC to close</span>
          <button
            type="button"
            onClick={handleOpenSearchPage}
            className="font-body font-semibold uppercase tracking-[0.1em] text-amber hover:text-foreground"
          >
            Open full search view
          </button>
        </div>
      </div>
    </div>
  );
}
