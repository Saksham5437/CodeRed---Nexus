import { Check, Trash2, X } from 'lucide-react';
import {
  useDismissNotificationMutation,
  useMarkAllNotificationsReadMutation,
  useMarkNotificationReadMutation,
  useNotificationsQuery,
} from '@/user/notifications/hooks/useNotifications';
import { useUserUiStore } from '@/user/shared/userUiStore';

const LEVEL_DOT = {
  success: 'bg-teal',
  error: 'bg-[var(--color-status-error)]',
  warning: 'bg-amber',
  info: 'bg-foreground-secondary',
} as const;

export function NotificationsPanel() {
  const open = useUserUiStore((state) => state.notificationsOpen);
  const setOpen = useUserUiStore((state) => state.setNotificationsOpen);

  const { data, isLoading, isError } = useNotificationsQuery();
  const markRead = useMarkNotificationReadMutation();
  const markAllRead = useMarkAllNotificationsReadMutation();
  const dismiss = useDismissNotificationMutation();

  if (!open) {
    return null;
  }

  return (
    <div
      role="dialog"
      aria-label="Notifications panel"
      data-testid="notifications-panel"
      className="absolute right-0 top-[calc(100%+8px)] z-50 w-[340px] max-w-[calc(100vw-2rem)] border border-[var(--color-border-strong)] bg-background-secondary"
    >
      <div className="flex items-center justify-between border-b border-[var(--color-border)] px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground">
            Notifications
          </span>
          {data && data.unread_count > 0 && (
            <span className="font-mono text-[11px] text-amber">
              ({data.unread_count})
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          {data && data.unread_count > 0 && (
            <button
              type="button"
              onClick={() => markAllRead.mutate()}
              className="font-body text-[10px] uppercase tracking-[0.1em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
            >
              Mark all read
            </button>
          )}
          <button
            type="button"
            onClick={() => setOpen(false)}
            aria-label="Close notifications"
            className="text-muted transition-colors duration-fast hover:text-amber"
          >
            <X className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      </div>

      <div className="max-h-[340px] overflow-y-auto">
        {isLoading && (
          <p className="p-5 font-mono text-xs text-muted">Loading notifications...</p>
        )}

        {isError && (
          <p className="p-5 font-body text-xs text-[var(--color-status-error)]">
            Unable to load notifications.
          </p>
        )}

        {!isLoading && !isError && data?.items.length === 0 && (
          <div className="p-6 text-center" data-testid="notifications-empty">
            <p className="label-kicker text-[10px] text-muted">All caught up</p>
            <p className="body-small mt-1.5 text-foreground-secondary">
              No workspace or security notifications yet.
            </p>
          </div>
        )}

        {data && data.items.length > 0 && (
          <ul className="divide-y divide-[var(--color-border)]">
            {data.items.map((item) => (
              <li
                key={item.id}
                className={`p-4 transition-colors duration-fast ${
                  item.is_read ? 'bg-background-secondary/40' : 'bg-background'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="flex items-center gap-2 font-body text-xs font-medium text-foreground">
                      <span
                        className={`h-1.5 w-1.5 shrink-0 rounded-full ${LEVEL_DOT[item.level]}`}
                      />
                      <span className="truncate">{item.title}</span>
                    </p>
                    <p className="mt-1 font-body text-xs text-foreground-secondary">
                      {item.message}
                    </p>
                  </div>

                  <div className="flex shrink-0 items-center gap-1.5">
                    {!item.is_read && (
                      <button
                        type="button"
                        onClick={() => markRead.mutate(item.id)}
                        aria-label={`Mark '${item.title}' as read`}
                        className="p-1 text-muted transition-colors duration-fast hover:text-teal"
                      >
                        <Check className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => dismiss.mutate(item.id)}
                      aria-label={`Dismiss '${item.title}'`}
                      className="p-1 text-muted transition-colors duration-fast hover:text-[var(--color-status-error)]"
                    >
                      <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
