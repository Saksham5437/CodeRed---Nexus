import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ApiClientError } from '@/types/api';
import { EntityInspector } from '@/user/explorer/components/EntityInspector';
import { GraphBreadcrumbs } from '@/user/explorer/components/GraphBreadcrumbs';
import {
  GraphCanvas,
  type GraphCanvasHandle,
} from '@/user/explorer/components/GraphCanvas';
import { GraphEmptyState } from '@/user/explorer/components/GraphEmptyState';
import { GraphFilters } from '@/user/explorer/components/GraphFilters';
import { GraphLegend } from '@/user/explorer/components/GraphLegend';
import { GraphLoadingState } from '@/user/explorer/components/GraphLoadingState';
import { GraphToolbar } from '@/user/explorer/components/GraphToolbar';
import { RelationshipInspector } from '@/user/explorer/components/RelationshipInspector';
import { useGraph } from '@/user/explorer/hooks/useGraph';
import { useGraphExpansion } from '@/user/explorer/hooks/useGraphExpansion';
import { useGraphFilters } from '@/user/explorer/hooks/useGraphFilters';
import { useGraphSelection } from '@/user/explorer/hooks/useGraphSelection';
import type { GraphNodeDto } from '@/user/explorer/types/graph.types';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

export function ExplorerPage() {
  const canvasRef = useRef<GraphCanvasHandle | null>(null);
  const [filtersOpen, setFiltersOpen] = useState(true);
  const [inspectorOpen, setInspectorOpen] = useState(true);

  // Collapse sidebars automatically on smaller viewports so the graph canvas has priority
  useEffect(() => {
    if (typeof window !== 'undefined' && window.innerWidth < 1024) {
      setFiltersOpen(false);
      setInspectorOpen(false);
    }
  }, []);

  const workspacesQuery = useWorkspacesQuery();
  const activeWorkspace = useMemo(() => {
    const items = workspacesQuery.data?.items ?? [];
    const activeId = workspacesQuery.data?.active_workspace_id;
    return items.find((w) => w.id === activeId) ?? items[0] ?? null;
  }, [workspacesQuery.data]);

  const workspaceId = activeWorkspace?.id ?? null;

  const {
    filters,
    hasActiveFilters,
    toggleEntityType,
    toggleRelationshipType,
    setApplication,
    setModule,
    setDatabaseName,
    setDirection,
    setDepth,
    clearAllFilters,
  } = useGraphFilters();

  const {
    selectedNodeId,
    selectedEdgeId,
    nodeDetailQuery,
    selectNode,
    selectEdge,
    clearSelection,
  } = useGraphSelection(workspaceId);

  const {
    abstractionLevel,
    setAbstractionLevel,
    layoutName,
    setLayoutName,
    nodes,
    edges,
    nodesMap,
    edgesMap,
    newlyDiscoveredNodeIds,
    newlyDiscoveredEdgeIds,
    highlightedNodeIds,
    highlightedEdgeIds,
    activeTraversalLabel,
    isLoading,
    error,
    statisticsError,
    overviewMeta,
    statistics,
    mergeDiscoveredElements,
    traversalMutation,
    focusNodeFromSearch,
    clearTraversalHighlight,
    collapseNonSelected,
    resetToCompleteOverview,
    seedDemoMutation,
  } = useGraph(workspaceId, filters, hasActiveFilters);

  const expansionMutation = useGraphExpansion(mergeDiscoveredElements);

  const handleSelectSearchNode = useCallback(
    (node: GraphNodeDto) => {
      focusNodeFromSearch(node);
      selectNode(node.id);
      setInspectorOpen(true);
      window.setTimeout(() => {
        canvasRef.current?.centerOnNode(node.id);
      }, 60);
    },
    [focusNodeFromSearch, selectNode],
  );

  const handleSelectNode = useCallback(
    (nodeId: string) => {
      selectNode(nodeId);
      setInspectorOpen(true);
    },
    [selectNode],
  );

  const handleSelectEdge = useCallback(
    (edgeId: string) => {
      selectEdge(edgeId);
      setInspectorOpen(true);
    },
    [selectEdge],
  );

  const handleExpandNode = useCallback(
    (nodeId: string, depth: number) => {
      if (!workspaceId) return;
      expansionMutation.mutate({
        workspace_id: workspaceId,
        node_id: nodeId,
        depth,
        direction: filters.direction,
        existing_node_ids: nodes.map((n) => n.id),
        entity_types: filters.entityTypes.length > 0 ? filters.entityTypes : undefined,
        relationship_types:
          filters.relationshipTypes.length > 0 ? filters.relationshipTypes : undefined,
        limit: 40,
      });
    },
    [expansionMutation, filters, nodes, workspaceId],
  );

  const handleTraverseNode = useCallback(
    (nodeId: string, direction: 'upstream' | 'downstream', depth: number) => {
      traversalMutation.mutate({
        nodeId,
        direction,
        depth,
      });
    },
    [traversalMutation],
  );

  const handleFocusNode = useCallback((nodeId: string) => {
    canvasRef.current?.centerOnNode(nodeId);
  }, []);

  const handleResetView = useCallback(() => {
    clearSelection();
    resetToCompleteOverview();
    canvasRef.current?.runLayout(layoutName);
    canvasRef.current?.fit();
  }, [clearSelection, layoutName, resetToCompleteOverview]);

  const selectedEdge = selectedEdgeId ? edgesMap[selectedEdgeId] : undefined;
  const fallbackNode = selectedNodeId ? nodesMap[selectedNodeId] : undefined;

  const graphError = error ?? statisticsError;
  const errorStatus =
    graphError instanceof ApiClientError
      ? graphError.status
      : typeof graphError === 'object' && graphError !== null && 'status' in graphError
        ? (graphError as { status?: unknown }).status
        : undefined;
  const errorCode =
    graphError instanceof ApiClientError
      ? graphError.code
      : typeof graphError === 'object' && graphError !== null && 'code' in graphError
        ? (graphError as { code?: unknown }).code
        : undefined;
  const isNeo4jUnconfigured =
    errorStatus === 503 ||
    errorCode === 'CONFIGURATION_ERROR' ||
    errorCode === 'GRAPH_DATABASE_ERROR';

  const isDemoDataset = Boolean(overviewMeta?.is_demo_dataset || statistics?.is_demo_dataset);

  const renderMainStage = () => {
    if (workspacesQuery.isLoading) {
      return <GraphLoadingState />;
    }
    if (!activeWorkspace) {
      return <GraphEmptyState mode="no-workspace" />;
    }
    if (isNeo4jUnconfigured) {
      return (
        <GraphEmptyState
          mode="unconfigured"
          errorDetail={graphError instanceof Error ? graphError.message : undefined}
        />
      );
    }
    if (isLoading && nodes.length === 0) {
      return <GraphLoadingState />;
    }
    if (graphError && nodes.length === 0) {
      return (
        <div
          data-testid="graph-error-state"
          className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
        >
          <p className="label-kicker text-[10px] text-amber">Query Error</p>
          <h2 className="heading-section mt-3 text-xl">Unable to load graph workspace.</h2>
          <p className="body-small mt-2 max-w-md text-foreground-secondary">
            {graphError instanceof Error
              ? graphError.message
              : 'An unexpected graph query failure occurred.'}
          </p>
          <button
            type="button"
            onClick={resetToCompleteOverview}
            className="mt-6 border border-foreground px-5 py-2 font-body text-xs uppercase tracking-[0.1em] text-foreground hover:border-amber hover:text-amber"
          >
            Retry Query
          </button>
        </div>
      );
    }
    if (nodes.length === 0 && !hasActiveFilters) {
      return (
        <GraphEmptyState
          mode="empty-graph"
          onSeedDemo={() => seedDemoMutation.mutate()}
          isSeeding={seedDemoMutation.isPending}
        />
      );
    }
    if (nodes.length === 0 && hasActiveFilters) {
      return (
        <div
          data-testid="graph-filter-empty-state"
          className="flex h-full min-h-[420px] flex-col items-center justify-center border border-[var(--color-border)] bg-background-secondary p-8 text-center"
        >
          <p className="label-kicker text-[10px] text-teal">Filtered Subgraph Empty</p>
          <h2 className="heading-section mt-3 text-xl">No entities match active filters.</h2>
          <p className="body-small mt-2 max-w-md text-foreground-secondary">
            Broaden your entity type, relationship, domain scope, or abstraction level selection to restore matching entities.
          </p>
          <button
            type="button"
            onClick={clearAllFilters}
            className="mt-6 border border-amber px-5 py-2 font-body text-xs uppercase tracking-[0.1em] text-amber hover:border-foreground hover:text-foreground"
          >
            Clear All Filters
          </button>
        </div>
      );
    }

    return (
      <GraphCanvas
        ref={canvasRef}
        nodes={nodes}
        edges={edges}
        layoutName={layoutName}
        selectedNodeId={selectedNodeId}
        selectedEdgeId={selectedEdgeId}
        highlightedNodeIds={highlightedNodeIds}
        highlightedEdgeIds={highlightedEdgeIds}
        newlyDiscoveredNodeIds={newlyDiscoveredNodeIds}
        newlyDiscoveredEdgeIds={newlyDiscoveredEdgeIds}
        activeTraversalLabel={activeTraversalLabel}
        onSelectNode={handleSelectNode}
        onSelectEdge={handleSelectEdge}
        onClearSelection={clearSelection}
        onClearTraversalHighlight={clearTraversalHighlight}
      />
    );
  };

  return (
    <div className="flex min-h-[calc(100vh-7.5rem)] flex-col gap-3">
      <GraphBreadcrumbs
        workspaceName={activeWorkspace?.name ?? null}
        isDemoDataset={isDemoDataset}
        totalNodes={statistics?.total_nodes ?? nodes.length}
        totalEdges={statistics?.total_relationships ?? edges.length}
        abstractionLevel={abstractionLevel}
        onChangeLevel={setAbstractionLevel}
      />

      <GraphToolbar
        workspaceId={workspaceId}
        layoutName={layoutName}
        onChangeLayout={(nextLayout) => setLayoutName(nextLayout)}
        onSelectSearchNode={handleSelectSearchNode}
        onZoomIn={() => canvasRef.current?.zoomIn()}
        onZoomOut={() => canvasRef.current?.zoomOut()}
        onFit={() => canvasRef.current?.fit()}
        onCenter={() => canvasRef.current?.center()}
        onReset={handleResetView}
        filtersOpen={filtersOpen}
        onToggleFilters={() => setFiltersOpen((prev) => !prev)}
        inspectorOpen={inspectorOpen}
        onToggleInspector={() => setInspectorOpen((prev) => !prev)}
      />

      {/* Main 3-Pane Workspace: Filters (Left) | Graph Canvas (Center) | Inspector (Right) */}
      <div className="relative flex flex-1 flex-col gap-3 lg:flex-row">
        {filtersOpen && (
          <div className="fixed inset-y-0 left-0 z-40 w-80 max-w-full bg-background p-2 lg:static lg:z-auto lg:w-72 lg:shrink-0 lg:p-0">
            <GraphFilters
              filters={filters}
              hasActiveFilters={hasActiveFilters}
              statistics={statistics}
              onToggleEntityType={toggleEntityType}
              onToggleRelationshipType={toggleRelationshipType}
              onChangeApplication={setApplication}
              onChangeModule={setModule}
              onChangeDatabase={setDatabaseName}
              onChangeDirection={setDirection}
              onChangeDepth={setDepth}
              onClearAll={clearAllFilters}
              onCloseMobile={() => setFiltersOpen(false)}
            />
          </div>
        )}

        <div className="min-w-0 flex-1">{renderMainStage()}</div>

        {inspectorOpen && (
          <div className="fixed inset-y-0 right-0 z-40 w-80 max-w-full bg-background p-2 lg:static lg:z-auto lg:w-80 lg:shrink-0 lg:p-0">
            {selectedEdge ? (
              <RelationshipInspector
                edge={selectedEdge}
                sourceNode={nodesMap[selectedEdge.source]}
                targetNode={nodesMap[selectedEdge.target]}
                onSelectNode={(nodeId) => {
                  handleSelectNode(nodeId);
                  canvasRef.current?.centerOnNode(nodeId);
                }}
                onClose={clearSelection}
              />
            ) : (
              <EntityInspector
                detail={nodeDetailQuery.data}
                fallbackNode={fallbackNode}
                isLoading={nodeDetailQuery.isLoading}
                isExpanding={expansionMutation.isPending}
                isTraversing={traversalMutation.isPending}
                traversalDepth={filters.depth}
                onExpand={handleExpandNode}
                onTraverse={handleTraverseNode}
                onFocusNode={handleFocusNode}
                onSelectConnectedNode={(nodeId) => {
                  handleSelectNode(nodeId);
                  canvasRef.current?.centerOnNode(nodeId);
                }}
                onSelectEdge={(edge) => handleSelectEdge(edge.id)}
                onCollapseOthers={(nodeId) => collapseNonSelected(nodeId)}
                onClose={
                  selectedNodeId
                    ? clearSelection
                    : () => setInspectorOpen(false)
                }
              />
            )}
          </div>
        )}
      </div>

      <GraphLegend />
    </div>
  );
}
