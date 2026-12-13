import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { ROUTES } from '@/app/config/routes';
import { useAuthStore } from '@/store/authStore';
import type { UserRole } from '@/types/auth';

interface RoleGuardProps {
  readonly allowedRoles: readonly UserRole[];
  readonly enforce?: boolean;
}

/**
 * Role-based route guard boundary.
 * Waits for silent refresh initialization before redirecting unauthenticated or unauthorized users.
 */
export function RoleGuard({
  allowedRoles,
  enforce = true,
}: RoleGuardProps) {
  const location = useLocation();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isInitializing = useAuthStore((state) => state.isInitializing);
  const user = useAuthStore((state) => state.user);

  if (!enforce) {
    return <Outlet />;
  }

  if (isInitializing) {
    return (
      <div
        data-testid="auth-loading"
        className="flex min-h-screen items-center justify-center bg-background font-mono text-xs uppercase tracking-[0.14em] text-muted"
      >
        Verifying session...
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    return <Navigate to={ROUTES.PUBLIC.LOGIN} state={{ from: location }} replace />;
  }

  if (!allowedRoles.includes(user.role)) {
    const fallbackRoute =
      user.role === 'admin' ? ROUTES.ADMIN.DASHBOARD : ROUTES.USER.DASHBOARD;
    return <Navigate to={fallbackRoute} replace />;
  }

  return <Outlet />;
}
