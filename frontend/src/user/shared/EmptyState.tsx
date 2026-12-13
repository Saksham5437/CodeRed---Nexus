import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

interface EmptyStateProps {
  readonly kicker?: string;
  readonly title: string;
  readonly description: string;
  readonly actionLabel?: string;
  readonly actionTo?: string;
  readonly onAction?: () => void;
  readonly children?: ReactNode;
}

/**
 * Editorial empty state component for unpopulated workspaces, graphs, activity, and searches.
 */
export function EmptyState({
  kicker = 'No Data Connected',
  title,
  description,
  actionLabel,
  actionTo,
  onAction,
  children,
}: EmptyStateProps) {
  return (
    <div
      data-testid="empty-state"
      className="border border-[var(--color-border)] bg-background-secondary/60 p-8"
    >
      <p className="label-kicker flex items-center gap-2 text-[10px] text-muted">
        <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
        {kicker}
      </p>
      <h3 className="heading-section mt-3 text-xl">{title}</h3>
      <p className="body-small mt-2 max-w-lg text-foreground-secondary">{description}</p>

      {(actionLabel || children) && (
        <div className="mt-6 flex flex-wrap items-center gap-3">
          {actionLabel && actionTo && (
            <Link
              to={actionTo}
              className="inline-flex items-center border border-foreground bg-foreground px-4 py-2 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              {actionLabel}
            </Link>
          )}
          {actionLabel && !actionTo && onAction && (
            <button
              type="button"
              onClick={onAction}
              className="inline-flex items-center border border-foreground bg-foreground px-4 py-2 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              {actionLabel}
            </button>
          )}
          {children}
        </div>
      )}
    </div>
  );
}
