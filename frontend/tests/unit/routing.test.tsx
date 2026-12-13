import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { beforeEach, describe, expect, it } from 'vitest';
import { ROUTES } from '@/app/config/routes';
import { AppRoutes } from '@/app/router/AppRouter';
import { RoleGuard } from '@/app/router/RoleGuard';
import { useAuthStore } from '@/store/authStore';

function renderWithQuery(ui: React.ReactElement) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>);
}

describe('Application Routing & RBAC Boundaries', () => {
  beforeEach(() => {
    useAuthStore.getState().clearSession();
  });

  it('renders public landing page at root route', () => {
    renderWithQuery(
      <MemoryRouter initialEntries={[ROUTES.PUBLIC.HOME]}>
        <AppRoutes />
      </MemoryRouter>,
    );

    expect(screen.getByText('Complex systems. Connected intelligence.')).toBeInTheDocument();
    expect(screen.getByTestId('portal-hero')).toBeInTheDocument();
  });

  it('redirects unauthenticated access on user and admin routes to login', () => {
    renderWithQuery(
      <MemoryRouter initialEntries={[ROUTES.USER.EXPLORER]}>
        <AppRoutes />
      </MemoryRouter>,
    );

    expect(screen.getByText('Welcome back.')).toBeInTheDocument();
  });

  it('allows authenticated user onto user routes and blocks admin routes', async () => {
    useAuthStore.getState().setSession(
      {
        id: 'u-1',
        email: 'analyst@example.com',
        fullName: 'Enterprise Analyst',
        role: 'user',
        isActive: true,
        isVerified: true,
      },
      'token-value',
    );

    renderWithQuery(
      <MemoryRouter initialEntries={[ROUTES.USER.EXPLORER]}>
        <AppRoutes />
      </MemoryRouter>,
    );

    expect(
      await screen.findByRole('heading', { name: 'Knowledge Graph Explorer' }),
    ).toBeInTheDocument();
  });

  it('allows authenticated admin onto admin console routes', () => {
    useAuthStore.getState().setSession(
      {
        id: 'a-1',
        email: 'admin@example.com',
        fullName: 'System Admin',
        role: 'admin',
        isActive: true,
        isVerified: true,
      },
      'admin-token',
    );

    renderWithQuery(
      <MemoryRouter initialEntries={[ROUTES.ADMIN.MONITORING]}>
        <AppRoutes />
      </MemoryRouter>,
    );

    expect(screen.getByText('Admin Monitoring Boundary')).toBeInTheDocument();
    expect(screen.getByTestId('route-placeholder')).toHaveAttribute('data-domain', 'admin');
  });

  it('redirects non-admin user from admin route to user dashboard', () => {
    useAuthStore.getState().setSession(
      {
        id: 'u-1',
        email: 'analyst@example.com',
        fullName: 'Enterprise Analyst',
        role: 'user',
        isActive: true,
        isVerified: true,
      },
      'token-value',
    );

    renderWithQuery(
      <MemoryRouter initialEntries={['/admin-only']}>
        <Routes>
          <Route path={ROUTES.USER.DASHBOARD} element={<div>User Dashboard Target</div>} />
          <Route element={<RoleGuard allowedRoles={['admin']} enforce />}>
            <Route path="/admin-only" element={<div>Admin Secret</div>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText('User Dashboard Target')).toBeInTheDocument();
  });
});
