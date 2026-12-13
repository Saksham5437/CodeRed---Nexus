import { useEffect } from 'react';
import { X } from 'lucide-react';
import { useUserUiStore } from '@/user/shared/userUiStore';

const LEVEL_BORDER = {
  success: 'border-teal',
  error: 'border-[var(--color-status-error)]',
  warning: 'border-amber',
  info: 'border-[var(--color-border-strong)]',
} as const;

const LEVEL_DOT = {
  success: 'bg-teal',
  error: 'bg-[var(--color-status-error)]',
  warning: 'bg-amber',
  info: 'bg-foreground-secondary',
} as const;

export function NotificationToastLayer() {
  const toasts = useUserUiStore((state) => state.toasts);
  const dismissToast = useUserUiStore((state) => state.dismissToast);

  useEffect(() => {
    if (toasts.length === 0) {
      return;
    }
    const timers = toasts.map((toast) =>
      window.setTimeout(() => dismissToast(toast.id), 4500),
    );
    return () => {
      timers.forEach((timer) => window.clearTimeout(timer));
    };
  }, [toasts, dismissToast]);

  if (toasts.length === 0) {
    return null;
  }

  return (
    <div
      aria-live="polite"
      aria-label="Application notifications"
      className="pointer-events-none fixed bottom-5 right-5 z-50 flex w-full max-w-sm flex-col gap-2.5 px-4 sm:px-0"
    >
      {toasts.map((toast) => (
        <div
          key={toast.id}
          role="status"
          data-testid="notification-toast"
          className={`pointer-events-auto flex items-start justify-between gap-3 border bg-background-secondary p-4 ${LEVEL_BORDER[toast.level]}`}
        >
          <div className="min-w-0">
            <p className="flex items-center gap-2 font-body text-xs font-semibold uppercase tracking-[0.08em] text-foreground">
              <span className={`h-1.5 w-1.5 shrink-0 rounded-full ${LEVEL_DOT[toast.level]}`} />
              {toast.title}
            </p>
            {toast.message && (
              <p className="mt-1 font-body text-xs text-foreground-secondary">
                {toast.message}
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={() => dismissToast(toast.id)}
            aria-label="Dismiss notification"
            className="text-muted transition-colors duration-fast hover:text-amber"
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      ))}
    </div>
  );
}
