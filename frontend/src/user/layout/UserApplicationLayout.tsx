import { Outlet } from 'react-router-dom';
import { ErrorBoundary } from '@/components/shared/ErrorBoundary';
import { UserSidebar } from '@/user/layout/UserSidebar';
import { UserTopbar } from '@/user/layout/UserTopbar';
import { NotificationToastLayer } from '@/user/notifications/NotificationToastLayer';
import { GlobalSearchModal } from '@/user/search/GlobalSearchModal';
import { HelpDialog } from '@/user/shared/HelpDialog';

/**
 * Persistent authenticated user application shell.
 */
export function UserApplicationLayout() {
  return (
    <div
      data-layout="user-app"
      className="flex min-h-screen overflow-x-clip bg-background text-foreground"
    >
      <UserSidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        <UserTopbar />

        <main className="mx-auto w-full max-w-[var(--layout-max-width)] flex-1 px-4 py-8 sm:px-8 sm:py-10">
          <ErrorBoundary fallbackTitle="Workspace view encountered an unexpected error.">
            <Outlet />
          </ErrorBoundary>
        </main>
      </div>

      <GlobalSearchModal />
      <HelpDialog />
      <NotificationToastLayer />
    </div>
  );
}
