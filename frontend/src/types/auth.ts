export type UserRole = 'user' | 'admin';

export interface AuthUser {
  readonly id: string;
  readonly email: string;
  readonly fullName: string;
  readonly role: UserRole;
  readonly isActive: boolean;
  readonly isVerified: boolean;
}

export interface AuthState {
  user: AuthUser | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  isInitializing: boolean;
  setSession: (user: AuthUser, accessToken: string) => void;
  setInitializing: (initializing: boolean) => void;
  clearSession: () => void;
}
