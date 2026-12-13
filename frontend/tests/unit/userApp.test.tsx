import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ROUTES } from '@/app/config/routes';
import { AppRoutes } from '@/app/router/AppRouter';
import { useAuthStore } from '@/store/authStore';
import { dashboardService } from '@/user/dashboard/services/dashboardService';
import { notificationService } from '@/user/notifications/services/notificationService';
import { userProfileService } from '@/user/profile/services/userProfileService';
import { searchService } from '@/user/search/services/searchService';
import { workspaceService } from '@/user/workspaces/services/workspaceService';

function renderUserApp(initialRoute: string) {
  const client = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <AppRoutes />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('Phase 04 — User Application & Dashboard', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    useAuthStore.getState().setSession(
      {
        id: 'user-1',
        email: 'ada@example.com',
        fullName: 'Ada Lovelace',
        role: 'user',
        isActive: true,
        isVerified: true,
      },
      'access-token-test',
    );

    vi.spyOn(workspaceService, 'list').mockResolvedValue({
      items: [],
      active_workspace_id: null,
    });
    vi.spyOn(notificationService, 'list').mockResolvedValue({
      items: [],
      unread_count: 0,
    });
    vi.spyOn(dashboardService, 'getOverview').mockResolvedValue({
      user_first_name: 'Ada',
      user_full_name: 'Ada Lovelace',
      active_workspace: null,
      workspace_count: 0,
      metrics: {
        graph_connected: false,
        total_entities: null,
        total_relationships: null,
        connected_data_sources: 0,
        recent_explorations: 0,
      },
    });
    vi.spyOn(dashboardService, 'getActivity').mockResolvedValue({ items: [] });
  });

  it('renders dashboard overview with personalized greeting and intentional empty states', async () => {
    renderUserApp(ROUTES.USER.DASHBOARD);

    expect(await screen.findByText('Your systems, connected.')).toBeInTheDocument();
    expect(screen.getByText(/Welcome back, Ada/i)).toBeInTheDocument();
    expect(screen.getByText('Nothing connected yet.')).toBeInTheDocument();
    expect(screen.getByText('No exploration history recorded.')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Explore Knowledge Graph/i })).toHaveAttribute(
      'href',
      '/app/explorer',
    );
  });

  it('displays API error state when dashboard fails to load', async () => {
    vi.spyOn(dashboardService, 'getOverview').mockRejectedValueOnce(
      new Error('Service temporarily unavailable'),
    );

    renderUserApp(ROUTES.USER.DASHBOARD);

    expect(await screen.findByText('Unable to load overview')).toBeInTheDocument();
    expect(screen.getByText('Service temporarily unavailable')).toBeInTheDocument();
  });

  it('creates and switches workspaces through workspace management and sidebar switcher', async () => {
    const ws1 = {
      id: 'ws-1',
      owner_id: 'user-1',
      owner_name: 'Ada Lovelace',
      name: 'Core Banking',
      description: 'COBOL and MySQL lineage',
      graph_status: 'disconnected' as const,
      data_source_status: 'none',
      last_synced_at: null,
      entity_count: null,
      relationship_count: null,
      data_source_count: 0,
      is_archived: false,
      is_active_context: true,
      created_at: '2026-12-13T10:00:00Z',
      updated_at: '2026-12-13T10:00:00Z',
    };
    const ws2 = {
      ...ws1,
      id: 'ws-2',
      name: 'Settlement Engine',
      is_active_context: false,
    };

    vi.spyOn(workspaceService, 'list').mockResolvedValue({
      items: [ws1, ws2],
      active_workspace_id: 'ws-1',
    });
    const createSpy = vi.spyOn(workspaceService, 'create').mockResolvedValueOnce(ws2);
    const activateSpy = vi.spyOn(workspaceService, 'activate').mockResolvedValueOnce({
      ...ws2,
      is_active_context: true,
    });

    renderUserApp(ROUTES.USER.WORKSPACES);

    expect(await screen.findByText('Authorized Workspaces')).toBeInTheDocument();
    expect(screen.getByTestId('workspace-card-ws-1')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Workspace name'), {
      target: { value: 'Settlement Engine' },
    });
    fireEvent.change(screen.getByLabelText('Description'), {
      target: { value: 'Payment topology' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create workspace' }));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledWith({
        name: 'Settlement Engine',
        description: 'Payment topology',
      });
    });

    // Sidebar switcher switches to ws-2
    fireEvent.click(screen.getByTestId('workspace-switcher-trigger'));
    fireEvent.click(screen.getByRole('option', { name: 'Settlement Engine' }));

    await waitFor(() => {
      expect(activateSpy).toHaveBeenCalledWith('ws-2');
    });
  });

  it('opens global search modal, searches authorized records, and opens notification panel', async () => {
    const searchSpy = vi.spyOn(searchService, 'search').mockResolvedValueOnce({
      query: 'Billing',
      scope: 'all',
      graph_connected: false,
      items: [
        {
          id: 'ws-9',
          category: 'workspace',
          title: 'Billing Mesh',
          subtitle: 'Enterprise billing graph',
          target_path: '/app/workspaces',
          workspace_id: 'ws-9',
        },
      ],
    });
    vi.spyOn(notificationService, 'list').mockResolvedValue({
      items: [
        {
          id: 'n-1',
          level: 'info',
          title: 'Workspace ready',
          message: 'Workspace initialization complete.',
          is_read: false,
          created_at: '2026-12-13T10:00:00Z',
        },
      ],
      unread_count: 1,
    });
    const markReadSpy = vi.spyOn(notificationService, 'markRead').mockResolvedValueOnce({
      id: 'n-1',
      level: 'info',
      title: 'Workspace ready',
      message: 'Workspace initialization complete.',
      is_read: true,
      created_at: '2026-12-13T10:00:00Z',
    });

    renderUserApp(ROUTES.USER.DASHBOARD);

    // Search modal interaction
    fireEvent.click(await screen.findByTestId('topbar-search-trigger'));
    expect(screen.getByTestId('global-search-modal')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Global search input'), {
      target: { value: 'Billing' },
    });

    await waitFor(() => {
      expect(searchSpy).toHaveBeenCalledWith('Billing', 'all', null);
    });
    expect(await screen.findByText('Billing Mesh')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Close global search' }));

    // Notifications panel interaction
    fireEvent.click(screen.getByTestId('topbar-notifications-trigger'));
    expect(await screen.findByTestId('notifications-panel')).toBeInTheDocument();
    expect(screen.getByText('Workspace ready')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: "Mark 'Workspace ready' as read" }));
    await waitFor(() => {
      expect(markReadSpy).toHaveBeenCalledWith('n-1');
    });
  });

  it('persists profile edits through the backend user profile service', async () => {
    vi.spyOn(userProfileService, 'getProfile').mockResolvedValueOnce({
      id: 'user-1',
      full_name: 'Ada Lovelace',
      email: 'ada@example.com',
      role: 'user',
      is_active: true,
      is_verified: true,
      created_at: '2026-12-13T10:00:00Z',
      last_login_at: null,
    });
    const updateProfileSpy = vi
      .spyOn(userProfileService, 'updateProfile')
      .mockResolvedValueOnce({
        id: 'user-1',
        full_name: 'Ada Byron',
        email: 'ada@example.com',
        role: 'user',
        is_active: true,
        is_verified: true,
        created_at: '2026-12-13T10:00:00Z',
        last_login_at: null,
      });

    renderUserApp(ROUTES.USER.PROFILE);

    const nameInput = await screen.findByLabelText('Full name');
    fireEvent.change(nameInput, { target: { value: 'Ada Byron' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save changes' }));

    await waitFor(() => {
      expect(updateProfileSpy).toHaveBeenCalledWith('Ada Byron');
    });
  });
});
