import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { ArrowRight, Search } from 'lucide-react';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { useGlobalSearchQuery } from '@/user/search/hooks/useGlobalSearch';
import { EmptyState } from '@/user/shared/EmptyState';
import { useUserUiStore } from '@/user/shared/userUiStore';
import type { SearchScope } from '@/user/types/user.types';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

const SCOPES: readonly { value: SearchScope; label: string }[] = [
  { value: 'all', label: 'All Scopes' },
  { value: 'programs', label: 'Programs' },
  { value: 'tables', label: 'Tables' },
  { value: 'fields', label: 'Database Fields' },
  { value: 'rules', label: 'Business Rules' },
  { value: 'entities', label: 'Graph Entities' },
  { value: 'workspaces', label: 'Workspaces' },
];

export function GraphSearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') ?? '';

  const [inputValue, setInputValue] = useState(initialQuery);
  const [submittedQuery, setSubmittedQuery] = useState(initialQuery);
  const [scope, setScope] = useState<SearchScope>('all');

  const recentSearches = useUserUiStore((state) => state.recentSearches);
  const recordSearchTerm = useUserUiStore((state) => state.recordSearchTerm);
  const clearRecentSearches = useUserUiStore((state) => state.clearRecentSearches);

  const { data: workspaceData } = useWorkspacesQuery();
  const activeWorkspaceId = workspaceData?.active_workspace_id ?? null;

  const { data, isLoading, isError, error } = useGlobalSearchQuery(
    submittedQuery,
    scope,
    activeWorkspaceId,
  );

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    const trimmed = inputValue.trim();
    setSubmittedQuery(trimmed);
    if (trimmed) {
      recordSearchTerm(trimmed);
      setSearchParams({ q: trimmed });
    } else {
      setSearchParams({});
    }
  };

  return (
    <div className="space-y-8" data-testid="graph-search-page">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-teal">
          <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
          Global Search Foundation
        </p>
        <h1 className="heading-display-lg mt-3">Search Entities & Workspaces</h1>
        <p className="body-regular mt-2 max-w-2xl text-foreground-secondary">
          Query across workspaces, programs, tables, database fields, business rules, and graph entities.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-amber"
              aria-hidden="true"
            />
            <input
              type="search"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Search programs, tables, fields, business rules, workspaces..."
              aria-label="Search query"
              className="w-full border border-[var(--color-border-strong)] bg-background-secondary py-3 pl-10 pr-4 font-body text-sm text-foreground placeholder:text-muted focus:border-amber focus:outline-none"
            />
          </div>

          <button
            type="submit"
            className="border border-foreground bg-foreground px-6 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
          >
            Search
          </button>
        </div>

        <div className="flex flex-wrap gap-2" role="group" aria-label="Search category scope">
          {SCOPES.map((item) => {
            const active = scope === item.value;
            return (
              <button
                key={item.value}
                type="button"
                onClick={() => setScope(item.value)}
                aria-pressed={active}
                className={`border px-3 py-1.5 font-body text-[11px] uppercase tracking-[0.1em] transition-colors duration-fast ${
                  active
                    ? 'border-amber text-amber'
                    : 'border-[var(--color-border)] bg-background-secondary text-foreground-secondary hover:text-foreground'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </div>
      </form>

      {/* Recent searches */}
      {!submittedQuery && (
        <div className="space-y-6">
          <div className="border border-[var(--color-border)] bg-background-secondary p-6">
            <div className="flex items-center justify-between">
              <h2 className="label-kicker text-[11px]">Recent Searches</h2>
              {recentSearches.length > 0 && (
                <button
                  type="button"
                  onClick={clearRecentSearches}
                  className="font-body text-[11px] uppercase tracking-[0.1em] text-muted hover:text-amber"
                >
                  Clear
                </button>
              )}
            </div>

            {recentSearches.length === 0 ? (
              <p className="body-small mt-3 text-muted">
                No search history yet in this session.
              </p>
            ) : (
              <div className="mt-4 flex flex-wrap gap-2">
                {recentSearches.map((term) => (
                  <button
                    key={term}
                    type="button"
                    onClick={() => {
                      setInputValue(term);
                      setSubmittedQuery(term);
                    }}
                    className="border border-[var(--color-border)] bg-background px-3 py-1.5 font-mono text-xs text-foreground-secondary hover:border-amber hover:text-amber"
                  >
                    {term}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Results area */}
      {submittedQuery && isLoading && (
        <div className="border border-[var(--color-border)] bg-background-secondary p-6 font-mono text-xs text-muted">
          Searching authorized workspace records...
        </div>
      )}

      {submittedQuery && isError && (
        <AuthMessage variant="error" title="Search error">
          {error instanceof Error ? error.message : 'Unable to execute search.'}
        </AuthMessage>
      )}

      {submittedQuery && data && (
        <div className="space-y-4">
          {!data.graph_connected && (
            <AuthMessage variant="info" title="Graph Search Boundary">
              Neo4j graph indexing is scheduled for the Graph Engine phase. Showing matching authorized workspace records without fabricated graph hits.
            </AuthMessage>
          )}

          {data.items.length === 0 ? (
            <EmptyState
              kicker="No Results"
              title={`No matches for "${data.query}"`}
              description="Try another workspace keyword or verify your active workspace connections."
            />
          ) : (
            <ul className="divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background-secondary">
              {data.items.map((item) => (
                <li key={item.id}>
                  <Link
                    to={item.target_path}
                    className="flex items-center justify-between p-5 transition-colors duration-fast hover:bg-background"
                  >
                    <div>
                      <p className="font-body text-sm font-medium text-foreground">
                        {item.title}
                      </p>
                      <p className="mt-1 font-mono text-[11px] text-muted">
                        {item.category.toUpperCase()} · {item.subtitle}
                      </p>
                    </div>
                    <ArrowRight className="h-4 w-4 text-amber" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
