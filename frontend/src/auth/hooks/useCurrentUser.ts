import { useQuery } from '@tanstack/react-query';
import { authService } from '@/auth/services/authService';
import { mapBackendUser } from '@/auth/types/auth.types';
import { useAuthStore } from '@/store/authStore';

export function useCurrentUser() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const accessToken = useAuthStore((state) => state.accessToken);

  return useQuery({
    queryKey: ['auth', 'me'],
    queryFn: async () => {
      const dto = await authService.me();
      return mapBackendUser(dto);
    },
    enabled: isAuthenticated && Boolean(accessToken),
    staleTime: 60_000,
    retry: false,
  });
}
