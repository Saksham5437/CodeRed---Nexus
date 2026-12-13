export type GraphStatus = 'disconnected' | 'syncing' | 'connected' | 'error';

export interface WorkspaceDto {
  readonly id: string;
  readonly owner_id: string;
  readonly owner_name: string;
  readonly name: string;
  readonly description: string;
  readonly graph_status: GraphStatus;
  readonly data_source_status: string;
  readonly last_synced_at: string | null;
  readonly entity_count: number | null;
  readonly relationship_count: number | null;
  readonly data_source_count: number;
  readonly is_archived: boolean;
  readonly is_active_context: boolean;
  readonly created_at: string;
  readonly updated_at: string;
}

export interface WorkspaceListDto {
  readonly items: readonly WorkspaceDto[];
  readonly active_workspace_id: string | null;
}

export interface DashboardMetricsDto {
  readonly graph_connected: boolean;
  readonly total_entities: number | null;
  readonly total_relationships: number | null;
  readonly connected_data_sources: number;
  readonly recent_explorations: number;
}

export interface DashboardOverviewDto {
  readonly user_first_name: string;
  readonly user_full_name: string;
  readonly active_workspace: WorkspaceDto | null;
  readonly workspace_count: number;
  readonly metrics: DashboardMetricsDto;
}

export interface ActivityItemDto {
  readonly id: string;
  readonly workspace_id: string | null;
  readonly activity_type: string;
  readonly summary: string;
  readonly target_path: string | null;
  readonly created_at: string;
}

export interface ActivityListDto {
  readonly items: readonly ActivityItemDto[];
}

export type NotificationLevel = 'success' | 'error' | 'warning' | 'info';

export interface NotificationDto {
  readonly id: string;
  readonly level: NotificationLevel;
  readonly title: string;
  readonly message: string;
  readonly is_read: boolean;
  readonly created_at: string;
}

export interface NotificationListDto {
  readonly items: readonly NotificationDto[];
  readonly unread_count: number;
}

export interface UserPreferencesDto {
  readonly active_workspace_id: string | null;
  readonly notify_security_alerts: boolean;
  readonly notify_workspace_events: boolean;
  readonly compact_density: boolean;
  readonly updated_at: string;
}

export interface UserSessionDto {
  readonly id: string;
  readonly created_at: string;
  readonly expires_at: string;
  readonly revoked_at: string | null;
  readonly is_current: boolean;
}

export type SearchScope =
  | 'all'
  | 'programs'
  | 'tables'
  | 'fields'
  | 'rules'
  | 'entities'
  | 'workspaces';

export interface SearchResultItemDto {
  readonly id: string;
  readonly category: 'workspace' | 'program' | 'table' | 'field' | 'rule' | 'entity';
  readonly title: string;
  readonly subtitle: string;
  readonly target_path: string;
  readonly workspace_id: string | null;
}

export interface GlobalSearchResponseDto {
  readonly query: string;
  readonly scope: SearchScope;
  readonly graph_connected: boolean;
  readonly items: readonly SearchResultItemDto[];
}

export interface ToastItem {
  readonly id: string;
  readonly level: NotificationLevel;
  readonly title: string;
  readonly message?: string;
}
