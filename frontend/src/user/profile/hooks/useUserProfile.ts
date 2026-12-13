import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { mapBackendUser } from '@/auth/types/auth.types';
import { useAuthStore } from '@/store/authStore';
import {
  type UpdatePreferencesInput,
  userProfileService,
} from '@/user/profile/services/userProfileService';
import { useUserUiStore } from '@/user/shared/userUiStore';

export function useUserProfileQuery() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: ['user', 'profile'],
    queryFn: () => userProfileService.getProfile(),
    enabled: isAuthenticated,
    staleTime: 30_000,
  });
}

export function useUpdateProfileMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (fullName: string) => userProfileService.updateProfile(fullName),
    onSuccess: (dto) => {
      const currentToken = useAuthStore.getState().accessToken;
      if (currentToken) {
        useAuthStore.getState().setSession(mapBackendUser(dto), currentToken);
      }
      void queryClient.invalidateQueries({ queryKey: ['user', 'profile'] });
      void queryClient.invalidateQueries({ queryKey: ['user', 'dashboard'] });
      void queryClient.invalidateQueries({ queryKey: ['auth', 'me'] });
      pushToast('success', 'Profile updated', 'Your display name has been saved.');
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to update profile', error.message);
    },
  });
}

export function useUserPreferencesQuery() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: ['user', 'preferences'],
    queryFn: () => userProfileService.getPreferences(),
    enabled: isAuthenticated,
    staleTime: 30_000,
  });
}

export function useUpdatePreferencesMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (input: UpdatePreferencesInput) => userProfileService.updatePreferences(input),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['user', 'preferences'] });
      pushToast('success', 'Preferences saved', 'Your workspace settings were updated.');
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to save preferences', error.message);
    },
  });
}

export function useUserSessionsQuery() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  return useQuery({
    queryKey: ['user', 'sessions'],
    queryFn: () => userProfileService.listSessions(),
    enabled: isAuthenticated,
    staleTime: 15_000,
  });
}

export function useRevokeSessionMutation() {
  const queryClient = useQueryClient();
  const pushToast = useUserUiStore((state) => state.pushToast);

  return useMutation({
    mutationFn: (sessionId: string) => userProfileService.revokeSession(sessionId),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['user', 'sessions'] });
      pushToast('info', 'Session revoked', 'The selected session token has been invalidated.');
    },
    onError: (error: Error) => {
      pushToast('error', 'Failed to revoke session', error.message);
    },
  });
}
