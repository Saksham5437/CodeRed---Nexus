import { Link } from 'react-router-dom';
import { PanelLeftClose, PanelLeftOpen, User as UserIcon, X } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { BRAND_CONFIG } from '@/constants/brand';
import { useAuthStore } from '@/store/authStore';
import { UserNavigation } from '@/user/layout/UserNavigation';
import { WorkspaceSwitcher } from '@/user/layout/WorkspaceSwitcher';
import { useUserUiStore } from '@/user/shared/userUiStore';

function SidebarInner({
  collapsed,
  isMobile = false,
}: {
  readonly collapsed: boolean;
  readonly isMobile?: boolean;
}) {
  const user = useAuthStore((state) => state.user);
  const toggleCollapsed = useUserUiStore((state) => state.toggleSidebarCollapsed);
  const setMobileNavOpen = useUserUiStore((state) => state.setMobileNavOpen);

  return (
    <div className="flex h-full flex-col bg-background-secondary">
      {/* PRODUCT header */}
      <div className="flex h-[var(--layout-header-height)] items-center justify-between border-b border-[var(--color-border)] px-4">
        <Link
          to={ROUTES.USER.DASHBOARD}
          onClick={() => setMobileNavOpen(false)}
          className="flex items-center gap-2 font-display text-base font-extrabold tracking-tight text-foreground transition-colors duration-fast hover:text-amber"
        >
          <span className="h-2 w-2 shrink-0 rounded-full bg-amber" aria-hidden="true" />
          {!collapsed && <span>{BRAND_CONFIG.wordmark}</span>}
        </Link>

        {isMobile ? (
          <button
            type="button"
            onClick={() => setMobileNavOpen(false)}
            aria-label="Close navigation sidebar"
            className="inline-flex h-8 w-8 items-center justify-center border border-[var(--color-border)] text-foreground-secondary hover:border-amber hover:text-amber"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        ) : (
          <button
            type="button"
            onClick={toggleCollapsed}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            data-testid="sidebar-collapse-toggle"
            className="inline-flex h-8 w-8 items-center justify-center text-muted transition-colors duration-fast hover:text-amber"
          >
            {collapsed ? (
              <PanelLeftOpen className="h-4 w-4" aria-hidden="true" />
            ) : (
              <PanelLeftClose className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        )}
      </div>

      {/* WORKSPACE switcher */}
      <WorkspaceSwitcher collapsed={collapsed} />

      {/* MAIN + MANAGEMENT + BOTTOM navigation */}
      <UserNavigation collapsed={collapsed} />

      {/* User Profile entry */}
      <div className="border-t border-[var(--color-border)] p-3">
        <Link
          to={ROUTES.USER.PROFILE}
          onClick={() => setMobileNavOpen(false)}
          title={collapsed ? user?.fullName ?? 'Profile' : undefined}
          className={`flex items-center gap-3 p-2 transition-colors duration-fast hover:bg-background ${
            collapsed ? 'justify-center' : ''
          }`}
        >
          <div className="flex h-8 w-8 shrink-0 items-center justify-center border border-[var(--color-border-strong)] bg-background text-amber">
            <UserIcon className="h-3.5 w-3.5" aria-hidden="true" />
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <p className="truncate font-body text-xs font-medium text-foreground">
                {user?.fullName ?? 'Account'}
              </p>
              <p className="truncate font-mono text-[10px] uppercase tracking-[0.1em] text-muted">
                {user?.role ?? 'user'}
              </p>
            </div>
          )}
        </Link>
      </div>
    </div>
  );
}

export function UserSidebar() {
  const collapsed = useUserUiStore((state) => state.sidebarCollapsed);
  const mobileNavOpen = useUserUiStore((state) => state.mobileNavOpen);
  const setMobileNavOpen = useUserUiStore((state) => state.setMobileNavOpen);

  return (
    <>
      {/* Desktop & tablet persistent/collapsible sidebar */}
      <aside
        aria-label="Workspace sidebar"
        data-testid="user-sidebar"
        className={`hidden shrink-0 border-r border-[var(--color-border)] transition-[width] duration-base lg:block ${
          collapsed ? 'w-[72px]' : 'w-[var(--layout-sidebar-width)]'
        }`}
      >
        <div className="sticky top-0 h-screen">
          <SidebarInner collapsed={collapsed} />
        </div>
      </aside>

      {/* Mobile slide-over drawer */}
      {mobileNavOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            onClick={() => setMobileNavOpen(false)}
            aria-hidden="true"
            className="fixed inset-0 bg-background/80 backdrop-blur-[4px]"
          />
          <aside
            aria-label="Mobile workspace sidebar"
            data-testid="user-mobile-sidebar"
            className="relative z-10 h-full w-[272px] border-r border-[var(--color-border-strong)]"
          >
            <SidebarInner collapsed={false} isMobile />
          </aside>
        </div>
      )}
    </>
  );
}
