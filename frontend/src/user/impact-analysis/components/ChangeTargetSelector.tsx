import { useState } from 'react';
import { Search } from 'lucide-react';
import { useImpactSearch } from '@/user/impact-analysis/hooks/useImpactAnalysis';
import type { GraphNodeDto } from '@/user/explorer/types/graph.types';

export function ChangeTargetSelector({ workspaceId, selected, onSelect }: { workspaceId: string; selected: GraphNodeDto | null; onSelect: (node: GraphNodeDto) => void }) {
  const [query, setQuery] = useState('');
  const search = useImpactSearch(workspaceId, query);
  return <section className="border border-[var(--color-border)] bg-background-secondary p-5">
    <div className="flex items-center justify-between"><div><p className="label-kicker text-[10px] text-teal">01 · Change target</p><h2 className="heading-section mt-2 text-xl">Select an enterprise entity</h2></div><span className="font-mono text-[10px] text-muted">NEO4J / READ ONLY</span></div>
    <div className="relative mt-5"><Search className="absolute left-3 top-3 h-4 w-4 text-muted" aria-hidden="true" /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search applications, tables, APIs, fields..." className="w-full border border-[var(--color-border)] bg-background px-10 py-3 font-body text-sm text-foreground outline-none focus:border-amber" /></div>
    {search.data?.items.length ? <div className="mt-2 divide-y divide-[var(--color-border)] border border-[var(--color-border)]">{search.data.items.map((node) => <button key={node.id} type="button" onClick={() => { onSelect(node); setQuery(node.name); }} className="flex w-full items-center justify-between px-4 py-3 text-left hover:bg-background"><span><span className="block font-body text-sm text-foreground">{node.name}</span><span className="font-mono text-[10px] text-muted">{node.entity_type} · {node.id}</span></span><span className="text-xs text-teal">Select</span></button>)}</div> : null}
    {selected ? <div className="mt-4 border-l-2 border-amber pl-4"><p className="font-mono text-[10px] uppercase tracking-[0.12em] text-amber">Selected target</p><p className="mt-1 font-body text-lg text-foreground">{selected.name}</p><p className="font-mono text-[11px] text-muted">{selected.entity_type} · {selected.description || 'No description in graph metadata.'}</p></div> : <p className="mt-4 font-body text-xs text-muted">Search the authorized workspace graph to begin.</p>}
  </section>;
}

