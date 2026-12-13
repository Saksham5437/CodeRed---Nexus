import { useMutation } from '@tanstack/react-query';
import { graphService, type ExpandGraphInput } from '@/user/explorer/services/graphService';
import type { GraphEdgeDto, GraphNodeDto } from '@/user/explorer/types/graph.types';
import { useUserUiStore } from '@/user/shared/userUiStore';

export function useGraphExpansion(
  onExpanded: (nodes: readonly GraphNodeDto[], edges: readonly GraphEdgeDto[]) => void,
) {
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (input: ExpandGraphInput) => graphService.expand(input),
    onSuccess: (result) => {
      onExpanded(result.nodes, result.edges);
      if (result.nodes.length === 0) {
        pushToast('info', 'No new neighbors', 'All direct connections are already visible.');
      } else {
        pushToast(
          'success',
          'Connections expanded',
          `Added ${result.nodes.length} entity(ies) to the canvas.`,
        );
      }
    },
    onError: (error: Error) => {
      pushToast('error', 'Expansion failed', error.message);
    },
  });
}
