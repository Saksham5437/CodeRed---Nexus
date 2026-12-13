import { apiClient } from '@/services/apiClient';
import type { NotificationDto, NotificationListDto } from '@/user/types/user.types';

export const notificationService = {
  list: () => apiClient.get<NotificationListDto>('/notifications'),

  markRead: (notificationId: string) =>
    apiClient.patch<NotificationDto>(`/notifications/${notificationId}/read`),

  markAllRead: () => apiClient.post<void>('/notifications/read-all'),

  dismiss: (notificationId: string) =>
    apiClient.delete<void>(`/notifications/${notificationId}`),
};
