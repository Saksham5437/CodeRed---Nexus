import { createContext, type ReactNode, useEffect } from 'react';
import { authService } from '@/auth/services/authService';
import { mapBackendUser } from '@/auth/types/auth.types';
import { readCookie } from '@/services/apiClient';
import { useAuthStore } from '@/store/authStore';
import type { AuthUser } from '@/types/auth';

interface AuthContextValue {
  readonly user: AuthUser | null;
  readonly isAuthenticated: boolean;
  readonly isInitializing: boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

interface AuthProviderProps {
  readonly children: ReactNode;
}

/**
 * Restores an existing HttpOnly refresh session on mount without storing tokens in localStorage.
 */
export function AuthProvider({ children }: AuthProviderProps) {
  const user = useAuthStore((state) => state.user);
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isInitializing = useAuthStore((state) => state.isInitializing);

  useEffect(() => {
    let active = true;

    async function bootstrapSession() {
      const state = useAuthStore.getState();
      if (state.isAuthenticated && state.accessToken) {
        state.setInitializing(false);
        return;
      }

      const hasSessionHint = Boolean(readCookie('kg_csrf_token'));
      if (!hasSessionHint) {
        state.setInitializing(false);
        return;
      }

      try {
        const session = await authService.refresh();
        if (!active) {
          return;
        }
        useAuthStore
          .getState()
          .setSession(mapBackendUser(session.user), session.access_token);
      } catch {
        if (!active) {
          return;
        }
        useAuthStore.getState().clearSession();
      }
    }

    void bootstrapSession();

    return () => {
      active = false;
    };
  }, []);

  return (
    <AuthContext.Provider value={{ user, isAuthenticated, isInitializing }}>
      {children}
    </AuthContext.Provider>
  );
}
