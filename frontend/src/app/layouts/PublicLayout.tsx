import { Outlet } from 'react-router-dom';

/**
 * Public layout boundary for landing and authentication routes.
 * Shares global design tokens while remaining decoupled from app shells.
 */
export function PublicLayout() {
  return (
    <div data-layout="public" className="min-h-screen bg-background text-foreground">
      <Outlet />
    </div>
  );
}
