import { useRef } from 'react';
import { GraphCanvas, type GraphCanvasHandle } from '@/user/explorer/components/GraphCanvas';
import type { GraphEdgeDto, GraphNodeDto, GraphLayoutName } from '@/user/explorer/types/graph.types';

export function BlastRadiusGraph({ nodes, edges, targetId }: { nodes: GraphNodeDto[]; edges: GraphEdgeDto[]; targetId: string }) {
  const ref = useRef<GraphCanvasHandle>(null);
  return <div><div className="mb-3 flex items-center justify-between"><div><p className="label-kicker text-[10px] text-teal">Blast radius</p><h2 className="heading-section mt-1 text-xl">Dependency propagation map</h2></div><button type="button" onClick={() => ref.current?.fit()} className="border border-[var(--color-border)] px-3 py-2 font-mono text-[10px] uppercase text-muted hover:text-amber">Fit graph</button></div><GraphCanvas ref={ref} nodes={nodes} edges={edges} layoutName={'dagre' as GraphLayoutName} selectedNodeId={targetId} selectedEdgeId={null} highlightedNodeIds={nodes.map((node) => node.id)} highlightedEdgeIds={edges.map((edge) => edge.id)} newlyDiscoveredNodeIds={[]} newlyDiscoveredEdgeIds={[]} activeTraversalLabel="Amber = selected change target · Teal = graph dependency" onSelectNode={() => undefined} onSelectEdge={() => undefined} onClearSelection={() => undefined} onClearTraversalHighlight={() => undefined} /></div>;
}

