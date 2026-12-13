import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Bell, ChevronRight, LogOut, Menu, Search, Settings, User as UserIcon } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useAuth } from '@/auth/hooks/useAuth';
import { useAuthStore } from '@/store/authStore';
import { NotificationsPanel } from '@/user/notifications/NotificationsPanel';
import { useNotificationsQuery } from '@/user/notifications/hooks/useNotifications';
import { useUserUiStore } from '@/user/shared/userUiStore';
import { useWorkspacesQuery } from '@/user/workspaces/hooks/useWorkspaces';

const ROUTE_META: Record<string, { title: string; breadcrumb: string }> = {
  [ROUTES.USER.DASHBOARD]: { title: 'Overview', breadcrumb: 'Overview' },
  [ROUTES.USER.EXPLORER]: { title: 'Knowledge Explorer', breadcrumb: 'Knowledge Explorer' },
  [ROUTES.USER.ASSISTANT]: { title: 'AI Assistant', breadcrumb: 'AI Assistant' },
  [ROUTES.USER.INGESTION]: { title: 'Data Ingestion', breadcrumb: 'Data Ingestion' },
  [ROUTES.USER.IMPACT_ANALYSIS]: { title: 'Impact Analysis', breadcrumb: 'Impact Analysis' },
  [ROUTES.USER.SEARCH]: { title: 'Graph Search', breadcrumb: 'Graph Search' },
  [ROUTES.USER.WORKSPACES]: { title: 'Workspaces', breadcrumb: 'Workspaces' },
  [ROUTES.USER.HISTORY]: { title: 'Exploration History', breadcrumb: 'History' },
  [ROUTES.USER.SETTINGS]: { title: 'Settings', breadcrumb: 'Settings' },
  [ROUTES.USER.PROFILE]: { title: 'User Profile', breadcrumb: 'Profile' },
};

export function UserTopbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);

  const user = useAuthStore((state) => state.user);
  const { logoutMutation } = useAuth();
  const { data: workspaceData } = useWorkspacesQuery();
  const { data: notificationData } = useNotificationsQuery();

  const setMobileNavOpen = useUserUiStore((state) => state.setMobileNavOpen);
  const setSearchModalOpen = useUserUiStore((state) => state.setSearchModalOpen);
  const notificationsOpen = useUserUiStore((state) => state.notificationsOpen);
  const setNotificationsOpen = useUserUiStore((state) => state.setNotificationsOpen);

  const meta = ROUTE_META[location.pathname] ?? {
    title: 'Workspace',
    breadcrumb: 'Workspace',
  };
  const activeWorkspace = workspaceData?.items.find((ws) => ws.is_active_context);
  const unreadCount = notificationData?.unread_count ?? 0;

  const handleLogout = async () => {
    setProfileMenuOpen(false);
    await logoutMutation.mutateAsync();
    navigate(ROUTES.PUBLIC.LOGIN, { replace: true });
  };

  return (
    <header className="sticky top-0 z-30 flex h-[var(--layout-header-height)] items-center justify-between gap-4 border-b border-[var(--color-border)] bg-background/95 px-4 backdrop-blur-[10px] sm:px-8">
      {/* Left: Mobile drawer button + Breadcrumbs + Page title */}
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={() => setMobileNavOpen(true)}
          aria-label="Open navigation sidebar"
          data-testid="mobile-sidebar-trigger"
          className="inline-flex h-9 w-9 items-center justify-center border border-[var(--color-border)] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber lg:hidden"
        >
          <Menu className="h-4 w-4" aria-hidden="true" />
        </button>

        <div className="min-w-0">
          <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-[0.12em] text-muted">
            <span className="truncate max-w-[140px]">
              {activeWorkspace ? activeWorkspace.name : 'Workspace'}
            </span>
            <ChevronRight className="h-3 w-3 shrink-0" aria-hidden="true" />
            <span className="truncate text-foreground-secondary">{meta.breadcrumb}</span>
          </nav>
          <p className="truncate font-display text-sm font-bold text-foreground sm:text-base">
            {meta.title}
          </p>
        </div>
      </div>

      {/* Right: Global search trigger, notifications, user profile menu */}
      <div className="flex items-center gap-2.5 sm:gap-3">
        <button
          type="button"
          onClick={() => setSearchModalOpen(true)}
          data-testid="topbar-search-trigger"
          aria-label="Open global search"
          className="flex items-center gap-2.5 border border-[var(--color-border)] bg-background-secondary px-3 py-1.5 font-body text-xs text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-foreground"
        >
          <Search className="h-3.5 w-3.5 text-amber" aria-hidden="true" />
          <span className="hidden md:inline">Search entities or workspaces...</span>
          <kbd className="hidden border border-[var(--color-border)] px-1.5 py-0.5 font-mono text-[10px] text-muted sm:inline">
            Ctrl+K
          </kbd>
        </button>

        {/* Notifications trigger & dropdown */}
        <div className="relative">
          <button
            type="button"
            onClick={() => {
              setProfileMenuOpen(false);
              setNotificationsOpen(!notificationsOpen);
            }}
            aria-expanded={notificationsOpen}
            aria-label="Toggle notifications"
            data-testid="topbar-notifications-trigger"
            className="relative inline-flex h-9 w-9 items-center justify-center border border-[var(--color-border)] bg-background-secondary text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
          >
            <Bell className="h-4 w-4" aria-hidden="true" />
            {unreadCount > 0 && (
              <span
                aria-label={`${unreadCount} unread notifications`}
                className="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-amber"
              />
            )}
          </button>

          <NotificationsPanel />
        </div>

        {/* Profile menu */}
        <div className="relative">
          <button
            type="button"
            onClick={() => {
              setNotificationsOpen(false);
              setProfileMenuOpen((prev) => !prev);
            }}
            aria-expanded={profileMenuOpen}
            aria-label="Open user profile menu"
            data-testid="topbar-profile-trigger"
            className="inline-flex h-9 items-center gap-2 border border-[var(--color-border)] bg-background-secondary px-2.5 text-xs text-foreground transition-colors duration-fast hover:border-amber"
          >
            <UserIcon className="h-3.5 w-3.5 text-teal" aria-hidden="true" />
            <span className="hidden max-w-[110px] truncate font-body sm:inline">
              {user?.fullName.split(' ')[0] ?? 'Account'}
            </span>
          </button>

          {profileMenuOpen && (
            <div
              role="menu"
              data-testid="topbar-profile-menu"
              className="absolute right-0 top-[calc(100%+8px)] z-50 w-56 border border-[var(--color-border-strong)] bg-background-secondary"
            >
              <div className="border-b border-[var(--color-border)] px-4 py-3">
                <p className="truncate font-body text-xs font-medium text-foreground">
                  {user?.fullName}
                </p>
                <p className="truncate font-mono text-[10px] text-muted">{user?.email}</p>
              </div>

              <div className="py-1">
                <Link
                  to={ROUTES.USER.PROFILE}
                  role="menuitem"
                  onClick={() => setProfileMenuOpen(false)}
                  className="flex items-center gap-2.5 px-4 py-2 font-body text-xs text-foreground-secondary transition-colors duration-fast hover:bg-background hover:text-amber"
                >
                  <UserIcon className="h-3.5 w-3.5" aria-hidden="true" />
                  Profile
                </Link>
                <Link
                  to={ROUTES.USER.SETTINGS}
                  role="menuitem"
                  onClick={() => setProfileMenuOpen(false)}
                  className="flex items-center gap-2.5 px-4 py-2 font-body text-xs text-foreground-secondary transition-colors duration-fast hover:bg-background hover:text-amber"
                >
                  <Settings className="h-3.5 w-3.5" aria-hidden="true" />
                  Settings
                </Link>
              </div>

              <div className="border-t border-[var(--color-border)] py-1">
                <button
                  type="button"
                  role="menuitem"
                  onClick={() => void handleLogout()}
                  disabled={logoutMutation.isPending}
                  className="flex w-full items-center gap-2.5 px-4 py-2 font-body text-xs text-[var(--color-status-error)] transition-colors duration-fast hover:bg-background disabled:opacity-50"
                >
                  <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
                  Sign out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
