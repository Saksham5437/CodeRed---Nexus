import { useMutation, useQueryClient } from '@tanstack/react-query';
import { authService } from '@/auth/services/authService';
import {
  type ForgotPasswordFormValues,
  type LoginFormValues,
  mapBackendUser,
  type RegisterFormValues,
} from '@/auth/types/auth.types';
import { useAuthStore } from '@/store/authStore';

export function useAuth() {
  const queryClient = useQueryClient();
  const user = useAuthStore((state) => state.user);
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const isInitializing = useAuthStore((state) => state.isInitializing);

  const loginMutation = useMutation({
    mutationFn: (values: LoginFormValues) => authService.login(values),
    onSuccess: (session) => {
      useAuthStore
        .getState()
        .setSession(mapBackendUser(session.user), session.access_token);
      void queryClient.invalidateQueries({ queryKey: ['auth', 'me'] });
    },
  });

  const registerMutation = useMutation({
    mutationFn: (values: RegisterFormValues) => authService.register(values),
  });

  const logoutMutation = useMutation({
    mutationFn: () => authService.logout(),
    onSettled: () => {
      useAuthStore.getState().clearSession();
      queryClient.clear();
    },
  });

  const forgotPasswordMutation = useMutation({
    mutationFn: (values: ForgotPasswordFormValues) => authService.forgotPassword(values),
  });

  const resetPasswordMutation = useMutation({
    mutationFn: (params: { token: string; newPassword: string; confirmPassword: string }) =>
      authService.resetPassword(params.token, params.newPassword, params.confirmPassword),
  });

  const verifyEmailMutation = useMutation({
    mutationFn: (token: string) => authService.verifyEmail(token),
  });

  const resendVerificationMutation = useMutation({
    mutationFn: (email: string) => authService.resendVerification(email),
  });

  return {
    user,
    isAuthenticated,
    isInitializing,
    loginMutation,
    registerMutation,
    logoutMutation,
    forgotPasswordMutation,
    resetPasswordMutation,
    verifyEmailMutation,
    resendVerificationMutation,
  };
}
