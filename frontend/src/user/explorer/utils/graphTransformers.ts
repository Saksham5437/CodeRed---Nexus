import type { ElementDefinition, StylesheetStyle } from 'cytoscape';
import type {
  EntityType,
  GraphEdgeDto,
  GraphNodeDto,
} from '@/user/explorer/types/graph.types';

export interface EntityVisualSpec {
  readonly shape: string;
  readonly borderColor: string;
  readonly borderStyle: 'solid' | 'dashed' | 'dotted';
  readonly accentRole: 'amber' | 'teal' | 'neutral';
  readonly shortTag: string;
}

export const ENTITY_VISUAL_MAP: Record<EntityType, EntityVisualSpec> = {
  APPLICATION: {
    shape: 'round-rectangle',
    borderColor: '#E8913C',
    borderStyle: 'solid',
    accentRole: 'amber',
    shortTag: 'APP',
  },
  MODULE: {
    shape: 'round-rectangle',
    borderColor: '#EDE7DC',
    borderStyle: 'solid',
    accentRole: 'neutral',
    shortTag: 'MOD',
  },
  PROGRAM: {
    shape: 'rectangle',
    borderColor: '#9EA5A8',
    borderStyle: 'solid',
    accentRole: 'neutral',
    shortTag: 'PRG',
  },
  FUNCTION: {
    shape: 'diamond',
    borderColor: '#9EA5A8',
    borderStyle: 'solid',
    accentRole: 'neutral',
    shortTag: 'FN',
  },
  DATABASE: {
    shape: 'barrel',
    borderColor: '#2E6B72',
    borderStyle: 'solid',
    accentRole: 'teal',
    shortTag: 'DB',
  },
  TABLE: {
    shape: 'rectangle',
    borderColor: '#2E6B72',
    borderStyle: 'solid',
    accentRole: 'teal',
    shortTag: 'TBL',
  },
  FIELD: {
    shape: 'tag',
    borderColor: '#2E6B72',
    borderStyle: 'dashed',
    accentRole: 'teal',
    shortTag: 'FLD',
  },
  BUSINESS_RULE: {
    shape: 'hexagon',
    borderColor: '#E8913C',
    borderStyle: 'dashed',
    accentRole: 'amber',
    shortTag: 'RULE',
  },
  API: {
    shape: 'ellipse',
    borderColor: '#E8913C',
    borderStyle: 'solid',
    accentRole: 'amber',
    shortTag: 'API',
  },
  SERVICE: {
    shape: 'round-rectangle',
    borderColor: '#EDE7DC',
    borderStyle: 'solid',
    accentRole: 'neutral',
    shortTag: 'SVC',
  },
  REPORT: {
    shape: 'cut-rectangle',
    borderColor: '#6C7378',
    borderStyle: 'solid',
    accentRole: 'neutral',
    shortTag: 'RPT',
  },
};

export function toCytoscapeNodes(nodes: readonly GraphNodeDto[]): ElementDefinition[] {
  return nodes.map((node) => {
    const spec = ENTITY_VISUAL_MAP[node.entity_type];
    return {
      group: 'nodes',
      data: {
        id: node.id,
        label: node.name,
        entityType: node.entity_type,
        shortTag: spec.shortTag,
        shape: spec.shape,
        borderColor: spec.borderColor,
        borderStyle: spec.borderStyle,
        abstractionLevel: node.abstraction_level,
      },
    };
  });
}

export function toCytoscapeEdges(edges: readonly GraphEdgeDto[]): ElementDefinition[] {
  return edges.map((edge) => ({
    group: 'edges',
    data: {
      id: edge.id,
      source: edge.source,
      target: edge.target,
      label: edge.relationship_type,
      relationshipType: edge.relationship_type,
    },
  }));
}

export function buildCytoscapeStylesheet(): StylesheetStyle[] {
  return [
    {
      selector: 'node',
      style: {
        shape: 'data(shape)' as unknown as 'round-rectangle',
        'background-color': '#101317',
        'border-color': 'data(borderColor)',
        'border-width': 1.25,
        'border-style': 'data(borderStyle)' as unknown as 'solid',
        label: 'data(label)',
        color: '#EDE7DC',
        'font-family': 'Sora, sans-serif',
        'font-size': 10,
        'font-weight': 500,
        'text-valign': 'bottom',
        'text-halign': 'center',
        'text-margin-y': 7,
        'text-wrap': 'ellipsis',
        'text-max-width': '128px',
        width: 34,
        height: 34,
        'overlay-opacity': 0,
      },
    },
    {
      selector: 'edge',
      style: {
        width: 1.15,
        'line-color': 'rgba(158, 165, 168, 0.35)',
        'target-arrow-color': 'rgba(158, 165, 168, 0.55)',
        'target-arrow-shape': 'triangle',
        'arrow-scale': 0.75,
        'curve-style': 'bezier',
        label: 'data(label)',
        color: '#6C7378',
        'font-family': 'Sora, sans-serif',
        'font-size': 8,
        'text-rotation': 'autorotate',
        'text-background-color': '#0A0C0E',
        'text-background-opacity': 0.85,
        'text-background-padding': '2px',
        'overlay-opacity': 0,
      },
    },
    {
      selector: 'node:selected',
      style: {
        'border-color': '#E8913C',
        'border-width': 2.5,
        'background-color': '#171B20',
        color: '#EDE7DC',
      },
    },
    {
      selector: 'edge:selected',
      style: {
        width: 2,
        'line-color': '#E8913C',
        'target-arrow-color': '#E8913C',
        color: '#E8913C',
      },
    },
    {
      selector: 'node.highlighted',
      style: {
        'border-color': '#E8913C',
        'border-width': 2,
      },
    },
    {
      selector: 'edge.highlighted',
      style: {
        width: 1.8,
        'line-color': '#E8913C',
        'target-arrow-color': '#E8913C',
        color: '#EDE7DC',
      },
    },
    {
      selector: 'node.newly-discovered',
      style: {
        'border-color': '#2E6B72',
        'border-width': 2.25,
      },
    },
    {
      selector: 'edge.newly-discovered',
      style: {
        'line-color': '#2E6B72',
        'target-arrow-color': '#2E6B72',
        width: 1.75,
      },
    },
    {
      selector: 'node.dimmed',
      style: {
        opacity: 0.22,
      },
    },
    {
      selector: 'edge.dimmed',
      style: {
        opacity: 0.14,
      },
    },
  ];
}
