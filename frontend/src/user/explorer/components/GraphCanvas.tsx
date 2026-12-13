import {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
} from 'react';
import cytoscape, { type Core } from 'cytoscape';
import { X } from 'lucide-react';
import type {
  GraphEdgeDto,
  GraphLayoutName,
  GraphNodeDto,
} from '@/user/explorer/types/graph.types';
import {
  ensureCytoscapeLayouts,
  getCytoscapeLayoutConfig,
} from '@/user/explorer/utils/graphLayouts';
import {
  buildCytoscapeStylesheet,
  toCytoscapeEdges,
  toCytoscapeNodes,
} from '@/user/explorer/utils/graphTransformers';

export interface GraphCanvasHandle {
  zoomIn: () => void;
  zoomOut: () => void;
  fit: () => void;
  center: () => void;
  runLayout: (layoutName: GraphLayoutName) => void;
  centerOnNode: (nodeId: string) => void;
}

interface GraphCanvasProps {
  readonly nodes: readonly GraphNodeDto[];
  readonly edges: readonly GraphEdgeDto[];
  readonly layoutName: GraphLayoutName;
  readonly selectedNodeId: string | null;
  readonly selectedEdgeId: string | null;
  readonly highlightedNodeIds: readonly string[];
  readonly highlightedEdgeIds: readonly string[];
  readonly newlyDiscoveredNodeIds: readonly string[];
  readonly newlyDiscoveredEdgeIds: readonly string[];
  readonly activeTraversalLabel: string | null;
  readonly onSelectNode: (nodeId: string) => void;
  readonly onSelectEdge: (edgeId: string) => void;
  readonly onClearSelection: () => void;
  readonly onClearTraversalHighlight: () => void;
}

export const GraphCanvas = forwardRef<GraphCanvasHandle, GraphCanvasProps>(
  function GraphCanvas(
    {
      nodes,
      edges,
      layoutName,
      selectedNodeId,
      selectedEdgeId,
      highlightedNodeIds,
      highlightedEdgeIds,
      newlyDiscoveredNodeIds,
      newlyDiscoveredEdgeIds,
      activeTraversalLabel,
      onSelectNode,
      onSelectEdge,
      onClearSelection,
      onClearTraversalHighlight,
    },
    ref,
  ) {
    const containerRef = useRef<HTMLDivElement | null>(null);
    const cyRef = useRef<Core | null>(null);
    const prevLayoutRef = useRef<GraphLayoutName>(layoutName);

    const callbacksRef = useRef({
      onSelectNode,
      onSelectEdge,
      onClearSelection,
    });
    callbacksRef.current = { onSelectNode, onSelectEdge, onClearSelection };

    // Initialize Cytoscape instance once on mount
    useEffect(() => {
      const container = containerRef.current;
      if (!container) {
        return undefined;
      }

      ensureCytoscapeLayouts();

      const isJsdom =
        typeof navigator !== 'undefined' &&
        navigator.userAgent.toLowerCase().includes('jsdom');

      let hasCanvasSupport = false;
      if (!isJsdom) {
        try {
          hasCanvasSupport = Boolean(
            container.ownerDocument.createElement('canvas').getContext('2d'),
          );
        } catch {
          hasCanvasSupport = false;
        }
      }

      const instance = hasCanvasSupport
        ? cytoscape({
            container,
            elements: [],
            style: buildCytoscapeStylesheet(),
            minZoom: 0.2,
            maxZoom: 3,
            boxSelectionEnabled: false,
            autoungrabify: false,
            userZoomingEnabled: true,
            userPanningEnabled: true,
          })
        : cytoscape({
            headless: true,
            styleEnabled: true,
            elements: [],
            style: buildCytoscapeStylesheet(),
          });

      instance.on('tap', 'node', (event) => {
        const nodeId = String(event.target.id());
        callbacksRef.current.onSelectNode(nodeId);
      });

      instance.on('tap', 'edge', (event) => {
        const edgeId = String(event.target.id());
        callbacksRef.current.onSelectEdge(edgeId);
      });

      instance.on('tap', (event) => {
        if (event.target === instance) {
          callbacksRef.current.onClearSelection();
        }
      });

      cyRef.current = instance;

      return () => {
        instance.destroy();
        cyRef.current = null;
      };
    }, []);

    useImperativeHandle(
      ref,
      () => ({
        zoomIn: () => {
          const cy = cyRef.current;
          if (!cy) return;
          const nextZoom = Math.min(3, cy.zoom() * 1.25);
          cy.zoom({
            level: nextZoom,
            renderedPosition: {
              x: cy.width() / 2,
              y: cy.height() / 2,
            },
          });
        },
        zoomOut: () => {
          const cy = cyRef.current;
          if (!cy) return;
          const nextZoom = Math.max(0.2, cy.zoom() * 0.8);
          cy.zoom({
            level: nextZoom,
            renderedPosition: {
              x: cy.width() / 2,
              y: cy.height() / 2,
            },
          });
        },
        fit: () => {
          const cy = cyRef.current;
          if (!cy || cy.elements().length === 0) return;
          cy.fit(cy.elements(), 44);
        },
        center: () => {
          const cy = cyRef.current;
          if (!cy || cy.elements().length === 0) return;
          cy.center(cy.elements());
        },
        runLayout: (targetLayout: GraphLayoutName) => {
          const cy = cyRef.current;
          if (!cy || cy.nodes().length === 0) return;
          cy.layout(getCytoscapeLayoutConfig(targetLayout, true)).run();
        },
        centerOnNode: (nodeId: string) => {
          const cy = cyRef.current;
          if (!cy) return;
          const target = cy.getElementById(nodeId);
          if (target.nonempty()) {
            cy.animate({
              center: { eles: target },
              zoom: Math.max(cy.zoom(), 1.1),
              duration: 280,
            });
          }
        },
      }),
      [],
    );

    // Incrementally sync nodes and edges while preserving existing node positions on expansion
    useEffect(() => {
      const cy = cyRef.current;
      if (!cy) return;

      const hadNodesBefore = cy.nodes().length > 0;
      const incomingNodeIds = new Set(nodes.map((n) => n.id));
      const incomingEdgeIds = new Set(edges.map((e) => e.id));

      const existingNodes = cy.nodes();
      const existingNodeIds = new Set<string>();
      existingNodes.forEach((n) => {
        existingNodeIds.add(n.id());
      });

      const existingEdgeIds = new Set<string>();
      cy.edges().forEach((e) => {
        existingEdgeIds.add(e.id());
      });

      const nodesToAdd = nodes.filter((n) => !existingNodeIds.has(n.id));
      const edgesToAdd = edges.filter(
        (e) =>
          !existingEdgeIds.has(e.id) &&
          incomingNodeIds.has(e.source) &&
          incomingNodeIds.has(e.target),
      );

      let removedAny = false;
      let addedAny = false;

      cy.batch(() => {
        cy.edges().forEach((edge) => {
          if (!incomingEdgeIds.has(edge.id())) {
            edge.remove();
            removedAny = true;
          }
        });

        cy.nodes().forEach((node) => {
          if (!incomingNodeIds.has(node.id())) {
            node.remove();
            removedAny = true;
          }
        });

        // Update data on surviving nodes without replacing their coordinates
        nodes.forEach((node) => {
          if (existingNodeIds.has(node.id)) {
            const el = cy.getElementById(node.id);
            if (el.nonempty()) {
              el.data('label', node.name);
              el.data('description', node.description);
            }
          }
        });

        if (nodesToAdd.length > 0) {
          addedAny = true;
          const defs = toCytoscapeNodes(nodesToAdd);
          if (hadNodesBefore) {
            // Seed newly expanded nodes near a connected anchor node before locked layout
            defs.forEach((def, index) => {
              const newId = String(def.data.id);
              const linkedEdge = edges.find(
                (edge) =>
                  (edge.source === newId && existingNodeIds.has(edge.target)) ||
                  (edge.target === newId && existingNodeIds.has(edge.source)),
              );
              const anchorId = linkedEdge
                ? linkedEdge.source === newId
                  ? linkedEdge.target
                  : linkedEdge.source
                : null;
              const anchorEl = anchorId ? cy.getElementById(anchorId) : null;
              const basePos =
                anchorEl && anchorEl.nonempty()
                  ? anchorEl.position()
                  : { x: cy.width() / 2 || 300, y: cy.height() / 2 || 220 };
              const angle = (index * Math.PI * 2) / Math.max(1, nodesToAdd.length);
              def.position = {
                x: basePos.x + Math.cos(angle) * 140,
                y: basePos.y + Math.sin(angle) * 140,
              };
            });
          }
          cy.add(defs);
        }

        if (edgesToAdd.length > 0) {
          addedAny = true;
          cy.add(toCytoscapeEdges(edgesToAdd));
        }
      });

      if (cy.nodes().length === 0) {
        return;
      }

      if (!hadNodesBefore && addedAny) {
        cy.layout(getCytoscapeLayoutConfig(layoutName, false)).run();
      } else if (hadNodesBefore && addedAny) {
        // Lock pre-existing nodes so expansion adds new neighbors around existing geometry
        const surviving = cy.nodes().filter((n) => existingNodeIds.has(n.id()));
        surviving.lock();
        try {
          cy.layout({
            ...getCytoscapeLayoutConfig(layoutName, true),
            fit: false,
            randomize: false,
          } as cytoscape.LayoutOptions).run();
        } finally {
          surviving.unlock();
        }
      } else if (removedAny && cy.nodes().length > 0) {
        cy.fit(cy.elements(), 44);
      }
    }, [nodes, edges, layoutName]);

    // Trigger layout recalculation explicitly when user switches layout algorithm
    useEffect(() => {
      if (prevLayoutRef.current === layoutName) {
        return;
      }
      prevLayoutRef.current = layoutName;
      const cy = cyRef.current;
      if (!cy || cy.nodes().length === 0) {
        return;
      }
      cy.layout(getCytoscapeLayoutConfig(layoutName, true)).run();
    }, [layoutName]);

    // Synchronize selection, neighbor highlighting, traversal path highlights, and newly-discovered styling
    useEffect(() => {
      const cy = cyRef.current;
      if (!cy) return;

      const highlightedNodeSet = new Set(highlightedNodeIds);
      const highlightedEdgeSet = new Set(highlightedEdgeIds);
      const newlyNodeSet = new Set(newlyDiscoveredNodeIds);
      const newlyEdgeSet = new Set(newlyDiscoveredEdgeIds);

      cy.batch(() => {
        cy.elements().removeClass('highlighted newly-discovered dimmed');
        cy.elements().unselect();

        if (selectedNodeId) {
          const target = cy.getElementById(selectedNodeId);
          if (target.nonempty()) {
            target.select();
          }
        } else if (selectedEdgeId) {
          const target = cy.getElementById(selectedEdgeId);
          if (target.nonempty()) {
            target.select();
          }
        }

        cy.nodes().forEach((n) => {
          if (newlyNodeSet.has(n.id())) {
            n.addClass('newly-discovered');
          }
        });
        cy.edges().forEach((e) => {
          if (newlyEdgeSet.has(e.id())) {
            e.addClass('newly-discovered');
          }
        });

        const hasExplicitTraversal =
          highlightedNodeSet.size > 0 || highlightedEdgeSet.size > 0;

        if (hasExplicitTraversal) {
          cy.nodes().forEach((n) => {
            if (highlightedNodeSet.has(n.id())) {
              n.addClass('highlighted');
            } else {
              n.addClass('dimmed');
            }
          });
          cy.edges().forEach((e) => {
            if (highlightedEdgeSet.has(e.id())) {
              e.addClass('highlighted');
            } else {
              e.addClass('dimmed');
            }
          });
          return;
        }

        if (selectedNodeId) {
          const selectedEl = cy.getElementById(selectedNodeId);
          if (selectedEl.nonempty()) {
            const neighborhood = selectedEl.closedNeighborhood();
            neighborhood.addClass('highlighted');
            cy.elements().difference(neighborhood).addClass('dimmed');
          }
        } else if (selectedEdgeId) {
          const selectedEl = cy.getElementById(selectedEdgeId);
          if (selectedEl.nonempty()) {
            const connected = selectedEl.connectedNodes().union(selectedEl);
            connected.addClass('highlighted');
            cy.elements().difference(connected).addClass('dimmed');
          }
        }
      });
    }, [
      nodes,
      edges,
      selectedNodeId,
      selectedEdgeId,
      highlightedNodeIds,
      highlightedEdgeIds,
      newlyDiscoveredNodeIds,
      newlyDiscoveredEdgeIds,
    ]);

    return (
      <div
        data-testid="graph-canvas-wrapper"
        className="relative h-full min-h-[460px] w-full overflow-hidden border border-[var(--color-border)] bg-background lg:min-h-[600px]"
      >
        <div
          ref={containerRef}
          data-testid="cytoscape-canvas"
          aria-label="Interactive Enterprise Knowledge Graph Canvas"
          className="h-full min-h-[460px] w-full cursor-grab active:cursor-grabbing lg:min-h-[600px]"
        />

        {activeTraversalLabel && (
          <div
            data-testid="active-traversal-banner"
            className="absolute left-3 top-3 z-10 flex items-center gap-3 border border-amber/60 bg-background-secondary/95 px-3 py-1.5"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
            <span className="font-mono text-[11px] text-foreground">
              {activeTraversalLabel}
            </span>
            <button
              type="button"
              onClick={onClearTraversalHighlight}
              aria-label="Clear traversal highlight"
              className="inline-flex items-center gap-1 font-mono text-[10px] uppercase tracking-[0.08em] text-muted hover:text-amber"
            >
              <X className="h-3 w-3" aria-hidden="true" />
              Clear
            </button>
          </div>
        )}

        <div className="pointer-events-none absolute bottom-3 left-3 z-10 border border-[var(--color-border)] bg-background-secondary/90 px-2.5 py-1 font-mono text-[10px] text-muted">
          Click entity or edge to inspect · Drag to reposition · Scroll to zoom
        </div>
      </div>
    );
  },
);
