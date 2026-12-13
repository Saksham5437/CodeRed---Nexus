import { create } from 'zustand';
import type { AuthState, AuthUser } from '@/types/auth';

/**
 * In-memory authentication session store.
 * Access tokens remain strictly in memory (never stored in localStorage).
 */
export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  accessToken: null,
  isAuthenticated: false,
  isInitializing: true,
  setSession: (user: AuthUser, accessToken: string) =>
    set({
      user,
      accessToken,
      isAuthenticated: true,
      isInitializing: false,
    }),
  setInitializing: (isInitializing: boolean) => set({ isInitializing }),
  clearSession: () =>
    set({
      user: null,
      accessToken: null,
      isAuthenticated: false,
      isInitializing: false,
    }),
}));
