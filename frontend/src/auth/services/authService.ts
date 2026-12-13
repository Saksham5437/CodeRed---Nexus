import { apiClient } from '@/services/apiClient';
import {
  type AuthSessionDto,
  type BackendUserDto,
  type ForgotPasswordFormValues,
  type LoginFormValues,
  type MessageResponseDto,
  type RegisterFormValues,
  type RegisterResponseDto,
} from '@/auth/types/auth.types';

export const authService = {
  register: (values: RegisterFormValues) =>
    apiClient.post<RegisterResponseDto>(
      '/auth/register',
      {
        full_name: values.fullName,
        email: values.email,
        password: values.password,
        confirm_password: values.confirmPassword,
        accept_terms: values.acceptTerms,
      },
      { skipAuthRefresh: true },
    ),

  login: (values: LoginFormValues) =>
    apiClient.post<AuthSessionDto>(
      '/auth/login',
      {
        email: values.email,
        password: values.password,
        remember_me: values.rememberMe,
      },
      { skipAuthRefresh: true },
    ),

  logout: () => apiClient.post<MessageResponseDto>('/auth/logout', undefined, { skipAuthRefresh: true }),

  refresh: () =>
    apiClient.post<AuthSessionDto>('/auth/refresh', undefined, {
      skipAuthRefresh: true,
    }),

  me: () => apiClient.get<BackendUserDto>('/auth/me'),

  verifyEmail: (token: string) =>
    apiClient.post<MessageResponseDto>(
      '/auth/verify-email',
      { token },
      { skipAuthRefresh: true },
    ),

  resendVerification: (email: string) =>
    apiClient.post<MessageResponseDto>(
      '/auth/resend-verification',
      { email },
      { skipAuthRefresh: true },
    ),

  forgotPassword: (values: ForgotPasswordFormValues) =>
    apiClient.post<MessageResponseDto>(
      '/auth/forgot-password',
      { email: values.email },
      { skipAuthRefresh: true },
    ),

  resetPassword: (token: string, newPassword: string, confirmPassword: string) =>
    apiClient.post<MessageResponseDto>(
      '/auth/reset-password',
      {
        token,
        new_password: newPassword,
        confirm_password: confirmPassword,
      },
      { skipAuthRefresh: true },
    ),
};
