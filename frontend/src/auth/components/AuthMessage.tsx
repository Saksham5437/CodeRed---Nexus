import type { ReactNode } from 'react';

interface AuthMessageProps {
  readonly variant: 'error' | 'success' | 'info';
  readonly title?: string;
  readonly children: ReactNode;
}

const VARIANT_STYLES = {
  error: 'border-[var(--color-status-error)] text-[var(--color-status-error)]',
  success: 'border-teal text-foreground',
  info: 'border-amber text-foreground',
} as const;

const DOT_STYLES = {
  error: 'bg-[var(--color-status-error)]',
  success: 'bg-teal',
  info: 'bg-amber',
} as const;

export function AuthMessage({ variant, title, children }: AuthMessageProps) {
  return (
    <div
      role={variant === 'error' ? 'alert' : 'status'}
      className={`border bg-background-secondary p-4 text-xs leading-relaxed ${VARIANT_STYLES[variant]}`}
    >
      {title && (
        <div className="mb-1 flex items-center gap-2 font-body font-semibold uppercase tracking-[0.1em] text-foreground">
          <span className={`h-1.5 w-1.5 rounded-full ${DOT_STYLES[variant]}`} aria-hidden="true" />
          {title}
        </div>
      )}
      <div className="font-body text-foreground-secondary">{children}</div>
    </div>
  );
}
