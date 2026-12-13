import { useCallback, useEffect, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { graphService } from '@/user/explorer/services/graphService';
import type {
  AbstractionLevel,
  GraphEdgeDto,
  GraphFilterState,
  GraphLayoutName,
  GraphNodeDto,
  TraversalDirection,
} from '@/user/explorer/types/graph.types';
import { useUserUiStore } from '@/user/shared/userUiStore';

export function useGraph(
  workspaceId: string | null,
  filters: GraphFilterState,
  hasActiveFilters: boolean,
) {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  const [abstractionLevel, setAbstractionLevel] = useState<AbstractionLevel>(2);
  const [layoutName, setLayoutName] = useState<GraphLayoutName>('fcose');
  const [nodesMap, setNodesMap] = useState<Record<string, GraphNodeDto>>({});
  const [edgesMap, setEdgesMap] = useState<Record<string, GraphEdgeDto>>({});
  const [newlyDiscoveredNodeIds, setNewlyDiscoveredNodeIds] = useState<string[]>([]);
  const [newlyDiscoveredEdgeIds, setNewlyDiscoveredEdgeIds] = useState<string[]>([]);
  const [highlightedNodeIds, setHighlightedNodeIds] = useState<string[]>([]);
  const [highlightedEdgeIds, setHighlightedEdgeIds] = useState<string[]>([]);
  const [activeTraversalLabel, setActiveTraversalLabel] = useState<string | null>(null);

  const overviewQuery = useQuery({
    queryKey: ['graph', 'overview', workspaceId, abstractionLevel],
    queryFn: () => graphService.getOverview(workspaceId!, abstractionLevel, 80),
    enabled: Boolean(workspaceId) && !hasActiveFilters,
    staleTime: 20_000,
    retry: false,
  });

  const filteredSubgraphQuery = useQuery({
    queryKey: ['graph', 'subgraph', workspaceId, abstractionLevel, filters],
    queryFn: () =>
      graphService.subgraph({
        workspace_id: workspaceId!,
        abstraction_level: filters.entityTypes.length === 0 ? abstractionLevel : null,
        entity_types: filters.entityTypes.length > 0 ? filters.entityTypes : undefined,
        relationship_types:
          filters.relationshipTypes.length > 0 ? filters.relationshipTypes : undefined,
        application: filters.application || null,
        module: filters.module || null,
        database_name: filters.databaseName || null,
        direction: filters.direction,
        depth: filters.depth,
        limit: 120,
      }),
    enabled: Boolean(workspaceId) && hasActiveFilters,
    staleTime: 15_000,
    retry: false,
  });

  const statisticsQuery = useQuery({
    queryKey: ['graph', 'statistics', workspaceId],
    queryFn: () => graphService.getStatistics(workspaceId!),
    enabled: Boolean(workspaceId),
    staleTime: 25_000,
    retry: false,
  });

  // Reset graph state cleanly when workspace changes
  useEffect(() => {
    setNodesMap({});
    setEdgesMap({});
    setNewlyDiscoveredNodeIds([]);
    setNewlyDiscoveredEdgeIds([]);
    setHighlightedNodeIds([]);
    setHighlightedEdgeIds([]);
    setActiveTraversalLabel(null);
  }, [workspaceId, abstractionLevel, hasActiveFilters]);

  // Populate active canvas maps from overview or filtered subgraph queries
  useEffect(() => {
    const source = hasActiveFilters ? filteredSubgraphQuery.data : overviewQuery.data;
    if (!source) {
      return;
    }

    const nextNodes: Record<string, GraphNodeDto> = {};
    for (const n of source.nodes) {
      nextNodes[n.id] = n;
    }
    const nextEdges: Record<string, GraphEdgeDto> = {};
    for (const e of source.edges) {
      nextEdges[e.id] = e;
    }
    setNodesMap(nextNodes);
    setEdgesMap(nextEdges);
    setNewlyDiscoveredNodeIds([]);
    setNewlyDiscoveredEdgeIds([]);
  }, [hasActiveFilters, overviewQuery.data, filteredSubgraphQuery.data]);

  const mergeDiscoveredElements = useCallback(
    (incomingNodes: readonly GraphNodeDto[], incomingEdges: readonly GraphEdgeDto[]) => {
      const addedNodes: string[] = [];
      const addedEdges: string[] = [];

      setNodesMap((prev) => {
        const next = { ...prev };
        for (const n of incomingNodes) {
          if (!next[n.id]) {
            addedNodes.push(n.id);
          }
          next[n.id] = n;
        }
        return next;
      });

      setEdgesMap((prev) => {
        const next = { ...prev };
        for (const e of incomingEdges) {
          if (!next[e.id]) {
            addedEdges.push(e.id);
          }
          next[e.id] = e;
        }
        return next;
      });

      setNewlyDiscoveredNodeIds(addedNodes);
      setNewlyDiscoveredEdgeIds(addedEdges);
    },
    [],
  );

  const traversalMutation = useMutation({
    mutationFn: async (params: {
      nodeId: string;
      direction: Exclude<TraversalDirection, 'all'>;
      depth: number;
    }) => {
      if (!workspaceId) {
        throw new Error('Select a workspace before traversing dependencies.');
      }
      return params.direction === 'upstream'
        ? graphService.getDependencies(workspaceId, params.nodeId, params.depth)
        : graphService.getDependents(workspaceId, params.nodeId, params.depth);
    },
    onSuccess: (result, variables) => {
      mergeDiscoveredElements(result.nodes, result.edges);
      setHighlightedNodeIds(result.nodes.map((n) => n.id));
      setHighlightedEdgeIds(result.edges.map((e) => e.id));
      setActiveTraversalLabel(
        variables.direction === 'upstream'
          ? `Upstream Dependencies (depth ${result.depth})`
          : `Downstream Dependents (depth ${result.depth})`,
      );
    },
    onError: (error: Error) => {
      pushToast('error', 'Traversal failed', error.message);
    },
  });

  const focusNodeFromSearch = useCallback(
    async (node: GraphNodeDto) => {
      if (!workspaceId) {
        return;
      }
      try {
        const neighbors = await graphService.getNeighbors(workspaceId, node.id, 'all');
        mergeDiscoveredElements([node, ...neighbors.nodes], neighbors.edges);
        setHighlightedNodeIds([node.id, ...neighbors.nodes.map((n) => n.id)]);
        setHighlightedEdgeIds(neighbors.edges.map((e) => e.id));
        setActiveTraversalLabel(`Focused: ${node.name}`);
      } catch (err) {
        mergeDiscoveredElements([node], []);
        setHighlightedNodeIds([node.id]);
        setHighlightedEdgeIds([]);
        setActiveTraversalLabel(`Focused: ${node.name}`);
        if (err instanceof Error) {
          pushToast('warning', 'Partial focus', err.message);
        }
      }
    },
    [workspaceId, mergeDiscoveredElements, pushToast],
  );

  const clearTraversalHighlight = useCallback(() => {
    setHighlightedNodeIds([]);
    setHighlightedEdgeIds([]);
    setNewlyDiscoveredNodeIds([]);
    setNewlyDiscoveredEdgeIds([]);
    setActiveTraversalLabel(null);
  }, []);

  const collapseNonSelected = useCallback((keepNodeId: string) => {
    setNodesMap((prev) => {
      const target = prev[keepNodeId];
      return target ? { [keepNodeId]: target } : prev;
    });
    setEdgesMap({});
    setHighlightedNodeIds([keepNodeId]);
    setHighlightedEdgeIds([]);
    setActiveTraversalLabel('Collapsed to focus entity');
  }, []);

  const resetToCompleteOverview = useCallback(() => {
    clearTraversalHighlight();
    void queryClient.invalidateQueries({ queryKey: ['graph', 'overview', workspaceId] });
    void queryClient.invalidateQueries({ queryKey: ['graph', 'subgraph', workspaceId] });
  }, [clearTraversalHighlight, queryClient, workspaceId]);

  const seedDemoMutation = useMutation({
    mutationFn: () => graphService.seedDemo(workspaceId!),
    onSuccess: (res) => {
      pushToast('success', 'Demonstration graph ready', res.message);
      void queryClient.invalidateQueries({ queryKey: ['graph'] });
      void queryClient.invalidateQueries({ queryKey: ['user', 'workspaces'] });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
    },
    onError: (error: Error) => {
      pushToast('error', 'Unable to seed demonstration graph', error.message);
    },
  });

  const nodes = useMemo(() => Object.values(nodesMap), [nodesMap]);
  const edges = useMemo(() => Object.values(edgesMap), [edgesMap]);

  const activeQuery = hasActiveFilters ? filteredSubgraphQuery : overviewQuery;

  return {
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
    isLoading: activeQuery.isLoading,
    isFetching: activeQuery.isFetching,
    error: activeQuery.error,
    statisticsError: statisticsQuery.error,
    overviewMeta: overviewQuery.data,
    statistics: statisticsQuery.data,
    mergeDiscoveredElements,
    traversalMutation,
    focusNodeFromSearch,
    clearTraversalHighlight,
    collapseNonSelected,
    resetToCompleteOverview,
    seedDemoMutation,
  };
}
