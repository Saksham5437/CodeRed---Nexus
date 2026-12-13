import { expect, test } from '@playwright/test';

const WORKSPACE_ID = 'ws-e2e-1';

const MOCK_NODES = [
  {
    id: 'app-customer-mgmt',
    name: 'CUSTOMER_MANAGEMENT_APP',
    entity_type: 'APPLICATION',
    workspace_id: WORKSPACE_ID,
    abstraction_level: 1,
    description: 'Core enterprise customer & billing suite.',
    application: 'CUSTOMER_MANAGEMENT_APP',
    module: null,
    database_name: null,
    source: 'enterprise_catalog',
    is_demo: true,
    created_at: '2026-12-13T10:00:00Z',
    metadata: { tier: 'mission-critical' },
  },
  {
    id: 'svc-order',
    name: 'ORDER_SERVICE',
    entity_type: 'SERVICE',
    workspace_id: WORKSPACE_ID,
    abstraction_level: 2,
    description: 'Order capture and settlement service.',
    application: 'CUSTOMER_MANAGEMENT_APP',
    module: 'ORDER_MODULE',
    database_name: null,
    source: 'service_registry',
    is_demo: true,
    created_at: '2026-12-13T10:00:00Z',
    metadata: { protocol: 'REST' },
  },
  {
    id: 'tbl-customer',
    name: 'CUSTOMER_TABLE',
    entity_type: 'TABLE',
    workspace_id: WORKSPACE_ID,
    abstraction_level: 5,
    description: 'Master customer entity table.',
    application: 'CUSTOMER_MANAGEMENT_APP',
    module: 'CUSTOMER_MODULE',
    database_name: 'CUSTOMER_DB',
    source: 'schema_catalog',
    is_demo: true,
    created_at: '2026-12-13T10:00:00Z',
    metadata: { primary_key: 'customer_id' },
  },
];

const MOCK_EDGES = [
  {
    id: 'rel-1',
    source: 'app-customer-mgmt',
    target: 'svc-order',
    relationship_type: 'CONTAINS',
    workspace_id: WORKSPACE_ID,
    direction: 'directed',
    description: 'Contains Order Service.',
    is_demo: true,
    metadata: {},
  },
  {
    id: 'rel-2',
    source: 'svc-order',
    target: 'tbl-customer',
    relationship_type: 'READS_FROM',
    workspace_id: WORKSPACE_ID,
    direction: 'directed',
    description: 'Order Service validates customers from CUSTOMER_TABLE.',
    is_demo: true,
    metadata: {},
  },
];

test.describe('Phase 05 — Knowledge Graph Explorer E2E', () => {
  test('renders Cytoscape workspace, search, entity inspection, layouts, and responsive mobile without overflow', async ({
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
          items: [
            {
              id: WORKSPACE_ID,
              name: 'Enterprise Graph Workspace',
              description: 'Production system telemetry',
              owner_id: 'user-e2e',
              owner_name: 'Ada Lovelace',
              is_archived: false,
              is_active_context: true,
              graph_status: 'connected',
              data_source_status: 'connected',
              data_source_count: 1,
              entity_count: 3,
              relationship_count: 2,
              last_synced_at: '2026-12-13T10:00:00Z',
              created_at: '2026-12-13T09:00:00Z',
              updated_at: '2026-12-13T10:00:00Z',
            },
          ],
          active_workspace_id: WORKSPACE_ID,
        }),
      }),
    );

    await page.route('**/api/v1/notifications', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ items: [], unread_count: 0 }),
      }),
    );

    await page.route('**/api/v1/graph/overview**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          workspace_id: WORKSPACE_ID,
          abstraction_level: 2,
          level_label: 'Applications & Systems',
          is_demo_dataset: true,
          nodes: MOCK_NODES,
          edges: MOCK_EDGES,
          total_nodes: MOCK_NODES.length,
          total_edges: MOCK_EDGES.length,
        }),
      }),
    );

    await page.route('**/api/v1/graph/statistics**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          workspace_id: WORKSPACE_ID,
          total_nodes: 3,
          total_relationships: 2,
          entity_type_counts: { APPLICATION: 1, SERVICE: 1, TABLE: 1 },
          relationship_type_counts: { CONTAINS: 1, READS_FROM: 1 },
          applications: ['CUSTOMER_MANAGEMENT_APP'],
          modules: ['CUSTOMER_MODULE', 'ORDER_MODULE'],
          databases: ['CUSTOMER_DB'],
          is_demo_dataset: true,
        }),
      }),
    );

    await page.route('**/api/v1/graph/search**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          workspace_id: WORKSPACE_ID,
          query: 'ORDER',
          items: [MOCK_NODES[1]],
        }),
      }),
    );

    await page.route('**/api/v1/graph/nodes/svc-order?**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          node: MOCK_NODES[1],
          incoming_relationships: [MOCK_EDGES[0]],
          outgoing_relationships: [MOCK_EDGES[1]],
          connected_nodes: [MOCK_NODES[0], MOCK_NODES[2]],
          connected_count: 2,
        }),
      }),
    );

    await page.route('**/api/v1/graph/nodes/svc-order/neighbors**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          workspace_id: WORKSPACE_ID,
          root_node_id: 'svc-order',
          direction: 'all',
          depth: 1,
          nodes: [MOCK_NODES[1], MOCK_NODES[2]],
          edges: [MOCK_EDGES[1]],
        }),
      }),
    );

    await page.route('**/api/v1/graph/nodes/svc-order/dependencies**', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          workspace_id: WORKSPACE_ID,
          root_node_id: 'svc-order',
          direction: 'upstream',
          depth: 2,
          nodes: [MOCK_NODES[1], MOCK_NODES[2]],
          edges: [MOCK_EDGES[1]],
        }),
      }),
    );

    await page.context().addCookies([
      {
        name: 'kg_csrf_token',
        value: 'e2e-csrf',
        domain: '127.0.0.1',
        path: '/',
      },
      {
        name: 'kg_refresh_token',
        value: 'e2e-refresh',
        domain: '127.0.0.1',
        path: '/',
      },
    ]);

    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto('/app/explorer');

    // Canvas mounts cleanly with visible dimensions
    const canvas = page.getByTestId('cytoscape-canvas');
    await expect(canvas).toBeVisible();
    const box = await canvas.boundingBox();
    expect(box).not.toBeNull();
    expect(box!.width).toBeGreaterThan(300);
    expect(box!.height).toBeGreaterThan(350);

    // Search -> select ORDER_SERVICE -> inspect -> upstream traversal
    await page.getByTestId('graph-search-input').fill('ORDER');
    await page.getByRole('option', { name: /ORDER_SERVICE/i }).click();

    await expect(page.getByTestId('entity-inspector')).toBeVisible();
    await page.getByTestId('view-upstream-button').click();
    await expect(page.getByTestId('active-traversal-banner')).toBeVisible();

    // Switch layout selector cleanly
    await page.getByTestId('graph-layout-select').selectOption('dagre');
    await expect(page.getByTestId('graph-layout-select')).toHaveValue('dagre');

    // Verify no desktop horizontal overflow
    const desktopOverflow = await page.evaluate(
      () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
    );
    expect(desktopOverflow).toBe(false);

    // Verify mobile viewport responsiveness & zero horizontal overflow
    await page.setViewportSize({ width: 390, height: 844 });
    await expect(page.getByTestId('cytoscape-canvas')).toBeVisible();
    const mobileOverflow = await page.evaluate(
      () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
    );
    expect(mobileOverflow).toBe(false);

    expect(consoleErrors).toEqual([]);
    expect(pageErrors).toEqual([]);
  });
});
