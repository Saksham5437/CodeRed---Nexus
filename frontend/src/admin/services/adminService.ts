import { apiClient } from '@/services/apiClient';
import type { AdminActivities, AdminUsers, ServiceHealth } from '@/admin/types/admin.types';
export const adminService = {
  users: () => apiClient.get<AdminUsers>('/admin/users'),
  setUserStatus: (id: string, isActive: boolean) => apiClient.patch(`/admin/users/${id}/status`, { is_active: isActive }),
  monitoring: () => apiClient.get<ServiceHealth>('/admin/monitoring'),
  auditLogs: () => apiClient.get<AdminActivities>('/admin/audit-logs'),
};

