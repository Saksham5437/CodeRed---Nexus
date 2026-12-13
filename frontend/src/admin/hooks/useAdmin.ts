import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { adminService } from '@/admin/services/adminService';
export function useAdminUsers() { return useQuery({ queryKey: ['admin-users'], queryFn: adminService.users }); }
export function useAdminMonitoring() { return useQuery({ queryKey: ['admin-monitoring'], queryFn: adminService.monitoring, refetchInterval: 15_000 }); }
export function useAdminAuditLogs() { return useQuery({ queryKey: ['admin-audit-logs'], queryFn: adminService.auditLogs }); }
export function useAdminUserStatus() { const qc = useQueryClient(); return useMutation({ mutationFn: ({ id, isActive }: { id: string; isActive: boolean }) => adminService.setUserStatus(id, isActive), onSuccess: () => void qc.invalidateQueries({ queryKey: ['admin-users'] }) }); }

