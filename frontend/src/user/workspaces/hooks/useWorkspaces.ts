import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import { useUserUiStore } from '@/user/shared/userUiStore';
import {
  type CreateWorkspaceInput,
  type UpdateWorkspaceInput,
  workspaceService,
} from '@/user/workspaces/services/workspaceService';

export const WORKSPACES_QUERY_KEY = ['user', 'workspaces'] as const;

export function useWorkspacesQuery() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: WORKSPACES_QUERY_KEY,
    queryFn: () => workspaceService.list(false),
    enabled: isAuthenticated,
    staleTime: 30_000,
  });
}

export function useCreateWorkspaceMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (input: CreateWorkspaceInput) => workspaceService.create(input),
    onSuccess: (workspace) => {
      void queryClient.invalidateQueries({ queryKey: WORKSPACES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
      void queryClient.invalidateQueries({ queryKey: ['user', 'notifications'] });
      pushToast('success', 'Workspace created', `'${workspace.name}' is now active.`);
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to create workspace', error.message);
    },
  });
}

export function useUpdateWorkspaceMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: ({ id, input }: { id: string; input: UpdateWorkspaceInput }) =>
      workspaceService.update(id, input),
    onSuccess: (workspace) => {
      void queryClient.invalidateQueries({ queryKey: WORKSPACES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
      pushToast('success', 'Workspace updated', `Saved changes to '${workspace.name}'.`);
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to update workspace', error.message);
    },
  });
}

export function useActivateWorkspaceMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (workspaceId: string) => workspaceService.activate(workspaceId),
    onSuccess: (workspace) => {
      void queryClient.invalidateQueries({ queryKey: WORKSPACES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
      pushToast('info', 'Workspace switched', `Active context set to '${workspace.name}'.`);
    },
    onError: (error: Error) => {
      pushToast('error', 'Unable to switch workspace', error.message);
    },
  });
}

export function useArchiveWorkspaceMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (workspaceId: string) => workspaceService.archive(workspaceId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: WORKSPACES_QUERY_KEY });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
      pushToast('warning', 'Workspace archived', 'The workspace has been moved out of active views.');
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to archive workspace', error.message);
    },
  });
}
