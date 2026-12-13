import { Outlet } from 'react-router-dom';

/**
 * Administrative console layout boundary.
 * Isolated from standard user and public shells.
 */
export function AdminLayout() {
  return (
    <div data-layout="admin" className="min-h-screen bg-background-secondary text-foreground">
      <Outlet />
    </div>
  );
}
