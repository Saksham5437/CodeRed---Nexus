import { Link } from 'react-router-dom';
import { Activity, ArrowRight, Bot, GitBranch, Search } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';

const ACTIONS = [
  {
    title: 'Explore Knowledge Graph',
    description: 'Inspect connected programs, tables, fields, and business rules.',
    to: ROUTES.USER.EXPLORER,
    icon: GitBranch,
  },
  {
    title: 'Ask AI Assistant',
    description: 'Query architecture dependencies using natural language.',
    to: ROUTES.USER.ASSISTANT,
    icon: Bot,
  },
  {
    title: 'Perform Impact Analysis',
    description: 'Trace upstream sources and downstream blast radius.',
    to: ROUTES.USER.IMPACT_ANALYSIS,
    icon: Activity,
  },
  {
    title: 'Search Entities',
    description: 'Locate workspaces, modules, schemas, and rules quickly.',
    to: ROUTES.USER.SEARCH,
    icon: Search,
  },
] as const;

export function QuickActions() {
  return (
    <section aria-labelledby="quick-actions-heading" className="space-y-4">
      <h2 id="quick-actions-heading" className="label-kicker text-[11px] text-foreground-secondary">
        Quick Actions
      </h2>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {ACTIONS.map((action) => {
          const Icon = action.icon;
          return (
            <Link
              key={action.to}
              to={action.to}
              className="group flex flex-col justify-between border border-[var(--color-border)] bg-background-secondary p-5 transition-colors duration-fast hover:border-amber"
            >
              <div>
                <div className="flex items-center justify-between">
                  <Icon className="h-4 w-4 text-teal transition-colors duration-fast group-hover:text-amber" />
                  <ArrowRight className="h-3.5 w-3.5 text-muted transition-colors duration-fast group-hover:text-amber" />
                </div>
                <h3 className="font-display mt-4 text-sm font-bold text-foreground">
                  {action.title}
                </h3>
                <p className="body-small mt-1.5 text-xs text-foreground-secondary">
                  {action.description}
                </p>
              </div>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
