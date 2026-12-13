import { NavLink } from 'react-router-dom';
import {
  Activity,
  Bot,
  FolderKanban,
  GitBranch,
  HelpCircle,
  History,
  Upload,
  LayoutDashboard,
  Search,
  Settings,
  type LucideIcon,
} from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { useUserUiStore } from '@/user/shared/userUiStore';

interface NavEntry {
  readonly label: string;
  readonly to: string;
  readonly icon: LucideIcon;
  readonly end?: boolean;
}

const MAIN_NAV: readonly NavEntry[] = [
  { label: 'Overview', to: ROUTES.USER.DASHBOARD, icon: LayoutDashboard, end: true },
  { label: 'Knowledge Explorer', to: ROUTES.USER.EXPLORER, icon: GitBranch },
  { label: 'AI Assistant', to: ROUTES.USER.ASSISTANT, icon: Bot },
  { label: 'Impact Analysis', to: ROUTES.USER.IMPACT_ANALYSIS, icon: Activity },
  { label: 'Graph Search', to: ROUTES.USER.SEARCH, icon: Search },
  { label: 'Data Ingestion', to: ROUTES.USER.INGESTION, icon: Upload },
];

const MANAGEMENT_NAV: readonly NavEntry[] = [
  { label: 'Workspaces', to: ROUTES.USER.WORKSPACES, icon: FolderKanban },
  { label: 'Exploration History', to: ROUTES.USER.HISTORY, icon: History },
];

interface UserNavigationProps {
  readonly collapsed: boolean;
}

function NavGroup({
  title,
  items,
  collapsed,
  onNavigate,
}: {
  readonly title: string;
  readonly items: readonly NavEntry[];
  readonly collapsed: boolean;
  readonly onNavigate: () => void;
}) {
  return (
    <div className="space-y-1">
      {!collapsed && (
        <p className="label-kicker px-4 pb-1.5 pt-2 text-[10px]">{title}</p>
      )}
      <ul className="space-y-0.5 px-2">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <li key={item.to} className="group relative">
              <NavLink
                to={item.to}
                end={item.end}
                onClick={onNavigate}
                title={collapsed ? item.label : undefined}
                aria-label={collapsed ? item.label : undefined}
                className={({ isActive }) =>
                  `flex items-center gap-3 border-l-2 px-3 py-2.5 font-body text-xs transition-colors duration-fast focus:outline-none focus-visible:text-amber ${
                    collapsed ? 'justify-center px-0' : ''
                  } ${
                    isActive
                      ? 'border-amber bg-background text-foreground font-medium'
                      : 'border-transparent text-foreground-secondary hover:bg-background/60 hover:text-foreground'
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </NavLink>

              {/* Accessible visual tooltip when sidebar is collapsed */}
              {collapsed && (
                <span
                  role="tooltip"
                  className="pointer-events-none absolute left-[calc(100%+8px)] top-1/2 z-50 hidden -translate-y-1/2 whitespace-nowrap border border-[var(--color-border-strong)] bg-background-secondary px-2.5 py-1 font-body text-[11px] text-foreground group-hover:block group-focus-within:block"
                >
                  {item.label}
                </span>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export function UserNavigation({ collapsed }: UserNavigationProps) {
  const setMobileNavOpen = useUserUiStore((state) => state.setMobileNavOpen);
  const setHelpOpen = useUserUiStore((state) => state.setHelpOpen);

  const closeMobile = () => setMobileNavOpen(false);

  return (
    <nav
      aria-label="User application navigation"
      className="flex flex-1 flex-col justify-between overflow-y-auto py-3"
    >
      <div className="space-y-5">
        <NavGroup
          title="Main Navigation"
          items={MAIN_NAV}
          collapsed={collapsed}
          onNavigate={closeMobile}
        />

        <NavGroup
          title="Management"
          items={MANAGEMENT_NAV}
          collapsed={collapsed}
          onNavigate={closeMobile}
        />
      </div>

      {/* Bottom utility links */}
      <div className="mt-6 space-y-0.5 border-t border-[var(--color-border)] px-2 pt-3">
        <div className="group relative">
          <NavLink
            to={ROUTES.USER.SETTINGS}
            onClick={closeMobile}
            title={collapsed ? 'Settings' : undefined}
            aria-label={collapsed ? 'Settings' : undefined}
            className={({ isActive }) =>
              `flex items-center gap-3 border-l-2 px-3 py-2.5 font-body text-xs transition-colors duration-fast ${
                collapsed ? 'justify-center px-0' : ''
              } ${
                isActive
                  ? 'border-amber bg-background text-foreground font-medium'
                  : 'border-transparent text-foreground-secondary hover:bg-background/60 hover:text-foreground'
              }`
            }
          >
            <Settings className="h-4 w-4 shrink-0" aria-hidden="true" />
            {!collapsed && <span>Settings</span>}
          </NavLink>
          {collapsed && (
            <span
              role="tooltip"
              className="pointer-events-none absolute left-[calc(100%+8px)] top-1/2 z-50 hidden -translate-y-1/2 whitespace-nowrap border border-[var(--color-border-strong)] bg-background-secondary px-2.5 py-1 font-body text-[11px] text-foreground group-hover:block group-focus-within:block"
            >
              Settings
            </span>
          )}
        </div>

        <div className="group relative">
          <button
            type="button"
            onClick={() => {
              closeMobile();
              setHelpOpen(true);
            }}
            title={collapsed ? 'Help' : undefined}
            aria-label="Help and keyboard shortcuts"
            className={`flex w-full items-center gap-3 border-l-2 border-transparent px-3 py-2.5 font-body text-xs text-foreground-secondary transition-colors duration-fast hover:bg-background/60 hover:text-foreground ${
              collapsed ? 'justify-center px-0' : ''
            }`}
          >
            <HelpCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
            {!collapsed && <span>Help</span>}
          </button>
          {collapsed && (
            <span
              role="tooltip"
              className="pointer-events-none absolute left-[calc(100%+8px)] top-1/2 z-50 hidden -translate-y-1/2 whitespace-nowrap border border-[var(--color-border-strong)] bg-background-secondary px-2.5 py-1 font-body text-[11px] text-foreground group-hover:block group-focus-within:block"
            >
              Help
            </span>
          )}
        </div>
      </div>
    </nav>
  );
}
