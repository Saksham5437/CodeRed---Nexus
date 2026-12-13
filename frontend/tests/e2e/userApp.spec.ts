import { expect, test } from '@playwright/test';

test.describe('Phase 04 — User Application Shell & Navigation E2E', () => {
  test('renders authenticated user workspace, supports sidebar collapse, Ctrl+K search, mobile drawer, and zero overflow', async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    const pageErrors: string[] = [];

    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });
    page.on('pageerror', (err) => {
      pageErrors.push(err.message);
    });

    // Mock authenticated session cookies & API responses cleanly for UI shell verification
    await page.route('**/api/v1/auth/refresh', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access_token: 'e2e-access-token',
          token_type: 'bearer',
          expires_in: 900,
          user: {
            id: 'user-e2e',
            full_name: 'Ada Lovelace',
            email: 'ada@example.com',
            role: 'user',
            is_active: true,
            is_verified: true,
            created_at: '2026-12-13T10:00:00Z',
            last_login_at: null,
          },
        }),
      }),
    );

    await page.route('**/api/v1/workspaces', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          items: [],
          active_workspace_id: null,
        }),
      }),
    );

    await page.route('**/api/v1/dashboard/overview**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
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
        }),
      }),
    );

    await page.route('**/api/v1/dashboard/activity**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ items: [] }),
      }),
    );

    await page.route('**/api/v1/notifications', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ items: [], unread_count: 0 }),
      }),
    );

    await page.context().addCookies([
      {
        name: 'kg_csrf_token',
        value: 'e2e-csrf',
        domain: '127.0.0.1',
        path: '/',
      },
    ]);

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/app');

    await expect(page.getByRole('heading', { name: 'Your systems, connected.' })).toBeVisible();
    await expect(page.getByText('Nothing connected yet.')).toBeVisible();

    // Collapse sidebar on desktop
    const sidebar = page.getByTestId('user-sidebar');
    const initialWidth = await sidebar.evaluate((el) => el.getBoundingClientRect().width);
    await page.getByTestId('sidebar-collapse-toggle').click();
    await page.waitForTimeout(260);
    const collapsedWidth = await sidebar.evaluate((el) => el.getBoundingClientRect().width);
    expect(collapsedWidth).toBeLessThan(initialWidth);

    // Ctrl+K opens global search modal
    await page.keyboard.press('Control+k');
    await expect(page.getByTestId('global-search-modal')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('global-search-modal')).toHaveCount(0);

    // Navigate to Workspaces & Explorer
    await page.getByRole('link', { name: 'Workspaces', exact: true }).click();
    await expect(page.getByRole('heading', { name: 'Authorized Workspaces' })).toBeVisible();

    // Mobile responsive check + drawer
    await page.setViewportSize({ width: 390, height: 844 });
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth,
    );
    expect(overflow).toBe(false);

    await page.getByTestId('mobile-sidebar-trigger').click();
    await expect(page.getByTestId('user-mobile-sidebar')).toBeVisible();

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });
});
