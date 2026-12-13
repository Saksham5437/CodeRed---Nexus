import { apiClient } from '@/services/apiClient';
import type { BackendUserDto } from '@/auth/types/auth.types';
import type { UserPreferencesDto, UserSessionDto } from '@/user/types/user.types';

export interface UpdatePreferencesInput {
  readonly notify_security_alerts?: boolean;
  readonly notify_workspace_events?: boolean;
  readonly compact_density?: boolean;
}

export const userProfileService = {
  getProfile: () => apiClient.get<BackendUserDto>('/users/me'),

  updateProfile: (fullName: string) =>
    apiClient.patch<BackendUserDto>('/users/me', { full_name: fullName }),

  getPreferences: () => apiClient.get<UserPreferencesDto>('/users/me/preferences'),

  updatePreferences: (input: UpdatePreferencesInput) =>
    apiClient.patch<UserPreferencesDto>('/users/me/preferences', input),

  listSessions: () => apiClient.get<UserSessionDto[]>('/users/me/sessions'),

  revokeSession: (sessionId: string) =>
    apiClient.delete<void>(`/users/me/sessions/${sessionId}`),
};
