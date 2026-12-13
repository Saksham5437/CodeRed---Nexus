import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ROUTES } from '@/app/config/routes';
import { authService } from '@/auth/services/authService';
import { ForgotPasswordPage } from '@/auth/pages/ForgotPasswordPage';
import { LoginPage } from '@/auth/pages/LoginPage';
import { RegisterPage } from '@/auth/pages/RegisterPage';
import { ResetPasswordPage } from '@/auth/pages/ResetPasswordPage';
import { VerifyEmailPage } from '@/auth/pages/VerifyEmailPage';
import { useAuthStore } from '@/store/authStore';
import { ApiClientError } from '@/types/api';

function renderAuthRoute(initialEntry: string) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });

  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <Routes>
          <Route path={ROUTES.PUBLIC.LOGIN} element={<LoginPage />} />
          <Route path={ROUTES.PUBLIC.REGISTER} element={<RegisterPage />} />
          <Route path={ROUTES.PUBLIC.FORGOT_PASSWORD} element={<ForgotPasswordPage />} />
          <Route path={ROUTES.PUBLIC.RESET_PASSWORD} element={<ResetPasswordPage />} />
          <Route path={ROUTES.PUBLIC.VERIFY_EMAIL} element={<VerifyEmailPage />} />
          <Route path={ROUTES.USER.DASHBOARD} element={<div>User App Destination</div>} />
          <Route path={ROUTES.ADMIN.DASHBOARD} element={<div>Admin Console Destination</div>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('Phase 03 — Frontend Authentication Forms & Flows', () => {
  beforeEach(() => {
    useAuthStore.getState().clearSession();
    vi.restoreAllMocks();
  });

  it('validates login fields, toggles password visibility, and redirects by role', async () => {
    const loginSpy = vi.spyOn(authService, 'login').mockResolvedValueOnce({
      access_token: 'jwt-admin-token',
      token_type: 'bearer',
      expires_in: 900,
      user: {
        id: 'admin-1',
        full_name: 'Admin User',
        email: 'admin@example.com',
        role: 'admin',
        is_active: true,
        is_verified: true,
        created_at: '2026-12-13T10:00:00Z',
        last_login_at: null,
      },
    });

    renderAuthRoute(ROUTES.PUBLIC.LOGIN);

    // Invalid empty submit triggers client-side validation
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
    expect(await screen.findByText('Enter a valid email address.')).toBeInTheDocument();

    // Password visibility toggle works
    const passwordInput = screen.getByLabelText('Password');
    expect(passwordInput).toHaveAttribute('type', 'password');
    fireEvent.click(screen.getByRole('button', { name: 'Show password' }));
    expect(passwordInput).toHaveAttribute('type', 'text');

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'admin@example.com' },
    });
    fireEvent.change(passwordInput, {
      target: { value: 'AdminStrong!2026' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await waitFor(() => {
      expect(screen.getByText('Admin Console Destination')).toBeInTheDocument();
    });
    expect(loginSpy).toHaveBeenCalledTimes(1);
    expect(useAuthStore.getState().user?.role).toBe('admin');
  });

  it('shows resend verification option when login encounters unverified account', async () => {
    vi.spyOn(authService, 'login').mockRejectedValueOnce(
      new ApiClientError(403, {
        code: 'EMAIL_NOT_VERIFIED',
        message: 'Please verify your email address before signing in.',
      }),
    );
    const resendSpy = vi.spyOn(authService, 'resendVerification').mockResolvedValueOnce({
      message: 'Verification email instructions have been processed.',
      email_dispatched: true,
    });

    renderAuthRoute(ROUTES.PUBLIC.LOGIN);

    fireEvent.change(screen.getByLabelText('Email address'), {
      target: { value: 'unverified@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'StrongPass!2026' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    expect(
      await screen.findByText('Please verify your email address before signing in.'),
    ).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Resend verification email' }));
    await waitFor(() => {
      expect(resendSpy).toHaveBeenCalledWith('unverified@example.com');
    });
    expect(
      await screen.findByText('Verification email instructions have been processed.'),
    ).toBeInTheDocument();
  });

  it('validates registration password strength, mismatch, and creates user verification state', async () => {
    const registerSpy = vi.spyOn(authService, 'register').mockResolvedValueOnce({
      message: 'Account created. Please check your email to verify your address before signing in.',
      email: 'ada@example.com',
      verification_required: true,
      email_dispatched: true,
    });

    renderAuthRoute(ROUTES.PUBLIC.REGISTER);

    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Ada Lovelace' } });
    fireEvent.change(screen.getByLabelText('Work email'), {
      target: { value: 'ada@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'weak' } });
    expect(screen.getByTestId('password-strength-label')).toHaveTextContent('Weak');

    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'StrongPassword!2026' },
    });
    expect(screen.getByTestId('password-strength-label')).toHaveTextContent('Strong');

    fireEvent.change(screen.getByLabelText('Confirm password'), {
      target: { value: 'MismatchPassword!2026' },
    });
    fireEvent.click(screen.getByRole('checkbox'));
    fireEvent.click(screen.getByRole('button', { name: 'Create account' }));

    expect(await screen.findByText('Passwords do not match.')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Confirm password'), {
      target: { value: 'StrongPassword!2026' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create account' }));

    expect(await screen.findByTestId('register-success-panel')).toBeInTheDocument();
    expect(registerSpy).toHaveBeenCalledTimes(1);
  });

  it('handles forgot-password, reset-password, and verify-email token workflows', async () => {
    vi.spyOn(authService, 'forgotPassword').mockResolvedValueOnce({
      message: 'If an account matches that email address, password reset instructions have been processed.',
      email_dispatched: true,
    });

    const { unmount } = renderAuthRoute(ROUTES.PUBLIC.FORGOT_PASSWORD);
    fireEvent.change(screen.getByLabelText('Work email'), {
      target: { value: 'ada@example.com' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Send reset instructions' }));
    expect(await screen.findByTestId('forgot-password-success')).toBeInTheDocument();
    unmount();

    const resetSpy = vi.spyOn(authService, 'resetPassword').mockResolvedValueOnce({
      message: 'Password updated successfully. Please sign in with your new password.',
    });
    const resetView = renderAuthRoute(`${ROUTES.PUBLIC.RESET_PASSWORD}?token=valid-reset-token-123456`);
    fireEvent.change(screen.getByLabelText('New password'), {
      target: { value: 'UpdatedStrong!2026' },
    });
    fireEvent.change(screen.getByLabelText('Confirm new password'), {
      target: { value: 'UpdatedStrong!2026' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Update password' }));
    expect(await screen.findByTestId('reset-password-success')).toBeInTheDocument();
    expect(resetSpy).toHaveBeenCalledWith(
      'valid-reset-token-123456',
      'UpdatedStrong!2026',
      'UpdatedStrong!2026',
    );
    resetView.unmount();

    const verifySpy = vi.spyOn(authService, 'verifyEmail').mockResolvedValueOnce({
      message: 'Email verified successfully. You may now sign in.',
    });
    renderAuthRoute(`${ROUTES.PUBLIC.VERIFY_EMAIL}?token=valid-verify-token-123456`);
    expect(await screen.findByTestId('verify-email-success')).toBeInTheDocument();
    expect(verifySpy).toHaveBeenCalledWith('valid-verify-token-123456');
  });
});
