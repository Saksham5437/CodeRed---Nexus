export interface AdminUser { id: string; full_name: string; email: string; role: 'user' | 'admin'; is_active: boolean; is_verified: boolean; created_at: string; last_login_at: string | null }
export interface AdminUsers { items: AdminUser[]; total: number; offset: number; limit: number }
export interface AdminActivity { id: string; user_id: string; workspace_id: string | null; activity_type: string; summary: string; target_path: string | null; created_at: string }
export interface AdminActivities { items: AdminActivity[]; total: number; offset: number; limit: number }
export interface ServiceHealth { status: 'ok' | 'degraded'; service: string; version: string; environment: string; dependencies: Record<string, { status: string; detail: string | null }> }

