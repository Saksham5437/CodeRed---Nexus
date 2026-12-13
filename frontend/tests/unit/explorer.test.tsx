import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ROUTES } from '@/app/config/routes';
import { AppRoutes } from '@/app/router/AppRouter';
import { useAuthStore } from '@/store/authStore';
import { ApiClientError } from '@/types/api';
import { graphService } from '@/user/explorer/services/graphService';
import type {
  GraphEdgeDto,
  GraphNodeDetailDto,
  GraphNodeDto,
  GraphStatisticsDto,
} from '@/user/explorer/types/graph.types';
import { notificationService } from '@/user/notifications/services/notificationService';
import { workspaceService } from '@/user/workspaces/services/workspaceService';

const WORKSPACE_ID = 'ws-explorer-1';

const APP_NODE: GraphNodeDto = {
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
};

const ORDER_NODE: GraphNodeDto = {
  id: 'svc-order',
  name: 'ORDER_SERVICE',
  entity_type: 'SERVICE',
  workspace_id: WORKSPACE_ID,
  abstraction_level: 2,
  description: 'Order capture and settlement orchestrator.',
  application: 'CUSTOMER_MANAGEMENT_APP',
  module: 'ORDER_MODULE',
  database_name: null,
  source: 'service_registry',
  is_demo: true,
  created_at: '2026-12-13T10:00:00Z',
  metadata: { protocol: 'REST/gRPC' },
};

const TABLE_NODE: GraphNodeDto = {
  id: 'tbl-customer',
  name: 'CUSTOMER_TABLE',
  entity_type: 'TABLE',
  workspace_id: WORKSPACE_ID,
  abstraction_level: 5,
  description: 'Master relational customer entity table.',
  application: 'CUSTOMER_MANAGEMENT_APP',
  module: 'CUSTOMER_MODULE',
  database_name: 'CUSTOMER_DB',
  source: 'schema_catalog',
  is_demo: true,
  created_at: '2026-12-13T10:00:00Z',
  metadata: { primary_key: 'customer_id' },
};

const EDGE_CONTAINS: GraphEdgeDto = {
  id: 'rel-1',
  source: 'app-customer-mgmt',
  target: 'svc-order',
  relationship_type: 'CONTAINS',
  workspace_id: WORKSPACE_ID,
  direction: 'directed',
  description: 'Application contains Order Service.',
  is_demo: true,
  metadata: {},
};

const EDGE_READS: GraphEdgeDto = {
  id: 'rel-2',
  source: 'svc-order',
  target: 'tbl-customer',
  relationship_type: 'READS_FROM',
  workspace_id: WORKSPACE_ID,
  direction: 'directed',
  description: 'Order Service validates customer records.',
  is_demo: true,
  metadata: {},
};

const SAMPLE_STATS: GraphStatisticsDto = {
  workspace_id: WORKSPACE_ID,
  total_nodes: 16,
  total_relationships: 23,
  entity_type_counts: {
    APPLICATION: 1,
    SERVICE: 2,
    TABLE: 2,
  },
  relationship_type_counts: {
    CONTAINS: 7,
    READS_FROM: 3,
  },
  applications: ['CUSTOMER_MANAGEMENT_APP'],
  modules: ['CUSTOMER_MODULE', 'ORDER_MODULE'],
  databases: ['CUSTOMER_DB'],
  is_demo_dataset: true,
};

function renderExplorer() {
  const client = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[ROUTES.USER.EXPLORER]}>
        <AppRoutes />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('Phase 05 — Intelligent Knowledge Graph Explorer', () => {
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
      items: [
        {
          id: WORKSPACE_ID,
          name: 'Core Enterprise',
          description: 'Primary production system map',
          owner_id: 'user-1',
          owner_name: 'Ada Lovelace',
          is_archived: false,
          is_active_context: true,
          graph_status: 'connected',
          data_source_status: 'connected',
          data_source_count: 1,
          entity_count: 16,
          relationship_count: 23,
          last_synced_at: '2026-12-13T10:00:00Z',
          created_at: '2026-12-13T09:00:00Z',
          updated_at: '2026-12-13T10:00:00Z',
        },
      ],
      active_workspace_id: WORKSPACE_ID,
    });

    vi.spyOn(notificationService, 'list').mockResolvedValue({
      items: [],
      unread_count: 0,
    });
  });

  it('displays Neo4j unconfigured state cleanly when backend returns 503', async () => {
    vi.spyOn(graphService, 'getOverview').mockRejectedValue(
      new ApiClientError(503, {
        code: 'CONFIGURATION_ERROR',
        message: 'Neo4j connection is not configured.',
      }),
    );
    vi.spyOn(graphService, 'getStatistics').mockRejectedValue(
      new ApiClientError(503, {
        code: 'CONFIGURATION_ERROR',
        message: 'Neo4j connection is not configured.',
      }),
    );

    renderExplorer();

    expect(
      await screen.findByTestId('graph-unconfigured-state'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Neo4j graph engine is not connected.'),
    ).toBeInTheDocument();
  });

  it('shows empty workspace state and seeds demonstration dataset explicitly when clicked', async () => {
    vi.spyOn(graphService, 'getOverview').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      abstraction_level: 2,
      level_label: 'Applications & Systems',
      is_demo_dataset: false,
      nodes: [],
      edges: [],
      total_nodes: 0,
      total_edges: 0,
    });
    vi.spyOn(graphService, 'getStatistics').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      total_nodes: 0,
      total_relationships: 0,
      entity_type_counts: {},
      relationship_type_counts: {},
      applications: [],
      modules: [],
      databases: [],
      is_demo_dataset: false,
    });
    const seedSpy = vi.spyOn(graphService, 'seedDemo').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      nodes_created: 16,
      relationships_created: 23,
      is_demo_dataset: true,
      message: 'Seeded 16 demo nodes and 23 relationships.',
    });

    renderExplorer();

    expect(await screen.findByTestId('graph-empty-state')).toBeInTheDocument();
    const seedBtn = screen.getByTestId('seed-demo-graph-btn');
    fireEvent.click(seedBtn);

    await waitFor(() => {
      expect(seedSpy).toHaveBeenCalledWith(WORKSPACE_ID);
    });
  });

  it('supports search selection, entity inspection, expansion without duplicates, and traversal', async () => {
    const overviewSpy = vi
      .spyOn(graphService, 'getOverview')
      .mockResolvedValue({
        workspace_id: WORKSPACE_ID,
        abstraction_level: 2,
        level_label: 'Applications & Systems',
        is_demo_dataset: true,
        nodes: [APP_NODE, ORDER_NODE],
        edges: [EDGE_CONTAINS],
        total_nodes: 2,
        total_edges: 1,
      });
    vi.spyOn(graphService, 'getStatistics').mockResolvedValue(SAMPLE_STATS);

    const searchSpy = vi.spyOn(graphService, 'search').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      query: 'ORDER',
      items: [ORDER_NODE],
    });

    const detailPayload: GraphNodeDetailDto = {
      node: ORDER_NODE,
      incoming_relationships: [EDGE_CONTAINS],
      outgoing_relationships: [EDGE_READS],
      connected_nodes: [APP_NODE, TABLE_NODE],
      connected_count: 2,
    };
    vi.spyOn(graphService, 'getNodeDetail').mockResolvedValue(detailPayload);

    vi.spyOn(graphService, 'getNeighbors').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      root_node_id: 'svc-order',
      direction: 'all',
      depth: 1,
      nodes: [ORDER_NODE, TABLE_NODE],
      edges: [EDGE_READS],
    });

    const expandSpy = vi.spyOn(graphService, 'expand').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      nodes: [TABLE_NODE],
      edges: [EDGE_READS],
      truncated: false,
    });

    const depSpy = vi.spyOn(graphService, 'getDependencies').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      root_node_id: 'svc-order',
      direction: 'upstream',
      depth: 2,
      nodes: [ORDER_NODE, TABLE_NODE],
      edges: [EDGE_READS],
    });

    const subgraphSpy = vi.spyOn(graphService, 'subgraph').mockResolvedValue({
      workspace_id: WORKSPACE_ID,
      nodes: [TABLE_NODE],
      edges: [],
      truncated: false,
    });

    renderExplorer();

    expect(await screen.findByTestId('cytoscape-canvas')).toBeInTheDocument();
    expect(screen.getByTestId('demo-dataset-badge')).toBeInTheDocument();

    // Search for ORDER_SERVICE and pick it from results
    const searchInput = screen.getByTestId('graph-search-input');
    fireEvent.change(searchInput, { target: { value: 'ORDER' } });

    await waitFor(() => {
      expect(searchSpy).toHaveBeenCalledWith(WORKSPACE_ID, 'ORDER');
    });

    const resultBtn = await screen.findByText('ORDER_SERVICE');
    fireEvent.click(resultBtn);

    // Inspector renders ORDER_SERVICE details & relationships
    expect(await screen.findByTestId('entity-inspector')).toBeInTheDocument();
    expect(screen.getByText('Order capture and settlement orchestrator.')).toBeInTheDocument();

    // Expand connections
    fireEvent.click(screen.getByTestId('expand-node-button'));
    await waitFor(() => {
      expect(expandSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          workspace_id: WORKSPACE_ID,
          node_id: 'svc-order',
        }),
      );
    });

    // Upstream traversal
    fireEvent.click(screen.getByTestId('view-upstream-button'));
    await waitFor(() => {
      expect(depSpy).toHaveBeenCalledWith(WORKSPACE_ID, 'svc-order', 2);
    });
    expect(await screen.findByTestId('active-traversal-banner')).toBeInTheDocument();

    // Inspect outgoing relationship edge directly from inspector
    const relInspectBtn = screen.getByLabelText('Inspect relationship rel-2');
    fireEvent.click(relInspectBtn);
    expect(await screen.findByTestId('relationship-inspector')).toBeInTheDocument();
    expect(screen.getByText('Order Service validates customer records.')).toBeInTheDocument();

    // Abstraction level switch L3 triggers query update
    fireEvent.click(screen.getByTestId('level-btn-3'));
    await waitFor(() => {
      expect(overviewSpy).toHaveBeenCalledWith(WORKSPACE_ID, 3, 80);
    });

    // Filter toggle -> subgraph endpoint, then Clear All restores overview
    fireEvent.click(screen.getByTestId('filter-entity-TABLE'));
    await waitFor(() => {
      expect(subgraphSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          workspace_id: WORKSPACE_ID,
          entity_types: ['TABLE'],
        }),
      );
    });

    fireEvent.click(screen.getByTestId('clear-all-filters-button'));
    await waitFor(() => {
      expect(overviewSpy).toHaveBeenCalled();
    });
  });
});
