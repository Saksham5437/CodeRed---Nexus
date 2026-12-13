import { useCallback, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { graphService } from '@/user/explorer/services/graphService';

export function useGraphSelection(workspaceId: string | null) {
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedEdgeId, setSelectedEdgeId] = useState<string | null>(null);

  const nodeDetailQuery = useQuery({
    queryKey: ['graph', 'node-detail', workspaceId, selectedNodeId],
    queryFn: () => graphService.getNodeDetail(workspaceId!, selectedNodeId!),
    enabled: Boolean(workspaceId && selectedNodeId),
    staleTime: 15_000,
  });

  const selectNode = useCallback((nodeId: string | null) => {
    setSelectedNodeId(nodeId);
    if (nodeId) {
      setSelectedEdgeId(null);
    }
  }, []);

  const selectEdge = useCallback((edgeId: string | null) => {
    setSelectedEdgeId(edgeId);
    if (edgeId) {
      setSelectedNodeId(null);
    }
  }, []);

  const clearSelection = useCallback(() => {
    setSelectedNodeId(null);
    setSelectedEdgeId(null);
  }, []);

  return {
    selectedNodeId,
    selectedEdgeId,
    nodeDetailQuery,
    selectNode,
    selectEdge,
    clearSelection,
  };
}
