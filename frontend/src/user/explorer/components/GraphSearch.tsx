import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Search, X } from 'lucide-react';
import { graphService } from '@/user/explorer/services/graphService';
import type { GraphNodeDto } from '@/user/explorer/types/graph.types';
import { useUserUiStore } from '@/user/shared/userUiStore';

interface GraphSearchProps {
  readonly workspaceId: string | null;
  readonly onSelectNode: (node: GraphNodeDto) => void;
}

export function GraphSearch({ workspaceId, onSelectNode }: GraphSearchProps) {
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);

  const recentSearches = useUserUiStore((state) => state.recentSearches);
  const recordSearchTerm = useUserUiStore((state) => state.recordSearchTerm);

  const trimmed = query.trim();
  const searchQuery = useQuery({
    queryKey: ['graph', 'search', workspaceId, trimmed],
    queryFn: () => graphService.search(workspaceId!, trimmed),
    enabled: Boolean(workspaceId && trimmed.length >= 1),
    staleTime: 15_000,
  });

  const results = searchQuery.data?.items ?? [];

  const handleChoose = (node: GraphNodeDto) => {
    recordSearchTerm(node.name);
    setQuery(node.name);
    setOpen(false);
    setActiveIndex(-1);
    onSelectNode(node);
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (!open) {
      return;
    }
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      setActiveIndex((prev) => (results.length > 0 ? (prev + 1) % results.length : -1));
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      setActiveIndex((prev) =>
        results.length > 0 ? (prev - 1 + results.length) % results.length : -1,
      );
    } else if (event.key === 'Enter' && activeIndex >= 0 && results[activeIndex]) {
      event.preventDefault();
      handleChoose(results[activeIndex]!);
    } else if (event.key === 'Escape') {
      setOpen(false);
    }
  };

  return (
    <div className="relative w-full sm:w-72">
      <div className="relative flex items-center border border-[var(--color-border)] bg-background">
        <Search className="ml-2.5 h-3.5 w-3.5 shrink-0 text-amber" aria-hidden="true" />
        <input
          type="search"
          value={query}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
            setActiveIndex(-1);
          }}
          onKeyDown={handleKeyDown}
          disabled={!workspaceId}
          placeholder="Find entity, table, rule..."
          aria-label="Search graph entities"
          aria-expanded={open}
          data-testid="graph-search-input"
          className="w-full bg-transparent px-2.5 py-1.5 font-body text-xs text-foreground placeholder:text-muted focus:outline-none disabled:opacity-50"
        />
        {query && (
          <button
            type="button"
            onClick={() => {
              setQuery('');
              setActiveIndex(-1);
            }}
            aria-label="Clear entity search"
            className="mr-2 text-muted hover:text-amber"
          >
            <X className="h-3 w-3" aria-hidden="true" />
          </button>
        )}
      </div>

      {open && workspaceId && (
        <div
          role="listbox"
          aria-label="Entity search results"
          data-testid="graph-search-dropdown"
          className="absolute inset-x-0 top-[calc(100%+4px)] z-40 max-h-72 overflow-y-auto border border-[var(--color-border-strong)] bg-background-secondary"
        >
          {!trimmed && recentSearches.length > 0 && (
            <div className="border-b border-[var(--color-border)] p-2.5">
              <p className="label-kicker text-[9px]">Recent</p>
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {recentSearches.slice(0, 4).map((term) => (
                  <button
                    key={term}
                    type="button"
                    onClick={() => setQuery(term)}
                    className="border border-[var(--color-border)] bg-background px-2 py-0.5 font-mono text-[10px] text-foreground-secondary hover:border-amber hover:text-amber"
                  >
                    {term}
                  </button>
                ))}
              </div>
            </div>
          )}

          {trimmed && searchQuery.isLoading && (
            <p className="p-3 font-mono text-[11px] text-muted">Searching Neo4j...</p>
          )}

          {trimmed && !searchQuery.isLoading && results.length === 0 && (
            <p className="p-3 font-body text-xs text-muted">
              No matching entities found.
            </p>
          )}

          {results.map((item, idx) => (
            <button
              key={item.id}
              type="button"
              role="option"
              aria-selected={idx === activeIndex}
              onClick={() => handleChoose(item)}
              className={`flex w-full items-center justify-between gap-2 border-b border-[var(--color-border)] px-3 py-2 text-left text-xs transition-colors duration-fast last:border-b-0 ${
                idx === activeIndex
                  ? 'bg-background text-amber'
                  : 'text-foreground hover:bg-background'
              }`}
            >
              <span className="truncate font-mono text-[11px]">{item.name}</span>
              <span className="shrink-0 font-mono text-[9px] uppercase tracking-[0.1em] text-teal">
                {item.entity_type}
              </span>
            </button>
          ))}

          <button
            type="button"
            onClick={() => setOpen(false)}
            className="w-full border-t border-[var(--color-border)] bg-background px-3 py-1.5 text-right font-mono text-[10px] text-muted hover:text-foreground"
          >
            Close
          </button>
        </div>
      )}
    </div>
  );
}
