import cytoscape, { type LayoutOptions } from 'cytoscape';
import dagre from 'cytoscape-dagre';
import fcose from 'cytoscape-fcose';
import type { GraphLayoutName } from '@/user/explorer/types/graph.types';

let layoutsRegistered = false;

export function ensureCytoscapeLayouts(): void {
  if (layoutsRegistered) {
    return;
  }
  cytoscape.use(fcose);
  cytoscape.use(dagre);
  layoutsRegistered = true;
}

export const GRAPH_LAYOUT_OPTIONS: readonly {
  readonly id: GraphLayoutName;
  readonly label: string;
}[] = [
  { id: 'fcose', label: 'Force-Directed' },
  { id: 'dagre', label: 'Hierarchical' },
  { id: 'circle', label: 'Circular' },
  { id: 'grid', label: 'Grid' },
  { id: 'cose', label: 'Compact Force' },
];

export function getCytoscapeLayoutConfig(
  layoutName: GraphLayoutName,
  animate = true,
): LayoutOptions {
  switch (layoutName) {
    case 'fcose':
      return {
        name: 'fcose',
        animate,
        animationDuration: animate ? 380 : 0,
        fit: true,
        padding: 44,
        nodeRepulsion: () => 5600,
        idealEdgeLength: () => 135,
        nodeSeparation: 85,
        randomize: false,
      } as unknown as LayoutOptions;
    case 'dagre':
      return {
        name: 'dagre',
        rankDir: 'LR',
        nodeSep: 48,
        rankSep: 92,
        edgeSep: 20,
        padding: 40,
        animate,
        animationDuration: animate ? 320 : 0,
        fit: true,
      } as unknown as LayoutOptions;
    case 'circle':
      return {
        name: 'circle',
        padding: 44,
        avoidOverlap: true,
        spacingFactor: 1.35,
        animate,
        animationDuration: animate ? 320 : 0,
        fit: true,
      };
    case 'grid':
      return {
        name: 'grid',
        padding: 44,
        avoidOverlap: true,
        condense: false,
        animate,
        animationDuration: animate ? 280 : 0,
        fit: true,
      };
    case 'cose':
    default:
      return {
        name: 'cose',
        padding: 44,
        nodeRepulsion: () => 6000,
        idealEdgeLength: () => 120,
        animate,
        animationDuration: animate ? 320 : 0,
        fit: true,
      };
  }
}
