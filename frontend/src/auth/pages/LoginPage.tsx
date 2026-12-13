import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthLayout } from '@/auth/components/AuthLayout';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { PasswordInput } from '@/auth/components/PasswordInput';
import { useAuth } from '@/auth/hooks/useAuth';
import { type LoginFormValues, loginSchema } from '@/auth/types/auth.types';
import { ApiClientError } from '@/types/api';

interface LocationState {
  from?: { pathname?: string };
}

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { loginMutation, resendVerificationMutation } = useAuth();
  const [resendEmail, setResendEmail] = useState<string | null>(null);
  const [resendMessage, setResendMessage] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    getValues,
    formState: { errors },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: '',
      password: '',
      rememberMe: false,
    },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setResendMessage(null);
    setResendEmail(null);
    try {
      const session = await loginMutation.mutateAsync(values);
      const fromPath = (location.state as LocationState | null)?.from?.pathname;
      if (fromPath && !fromPath.startsWith('/login')) {
        navigate(fromPath, { replace: true });
        return;
      }
      const target =
        session.user.role === 'admin' ? ROUTES.ADMIN.DASHBOARD : ROUTES.USER.DASHBOARD;
      navigate(target, { replace: true });
    } catch (err) {
      if (err instanceof ApiClientError && err.code === 'EMAIL_NOT_VERIFIED') {
        setResendEmail(values.email);
      }
    }
  };

  const handleResendVerification = async () => {
    const email = resendEmail ?? getValues('email');
    if (!email) {
      return;
    }
    const result = await resendVerificationMutation.mutateAsync(email);
    setResendMessage(result.message);
  };

  const apiError =
    loginMutation.error instanceof ApiClientError ? loginMutation.error : null;

  return (
    <AuthLayout
      sectionLabel="Workspace Access"
      heading="Welcome back."
      description="Continue exploring the connections behind your enterprise systems."
    >
      <div className="border-b border-[var(--color-border)] pb-5">
        <p className="label-kicker text-[10px] text-teal">Authenticated Entry</p>
        <h2 className="heading-section mt-2 text-2xl">Sign in</h2>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-6 space-y-5">
        {apiError && (
          <AuthMessage
            variant={apiError.code === 'EMAIL_NOT_VERIFIED' ? 'info' : 'error'}
            title={
              apiError.code === 'EMAIL_NOT_VERIFIED'
                ? 'Verification required'
                : 'Authentication failed'
            }
          >
            <p>{apiError.message}</p>
            {apiError.code === 'EMAIL_NOT_VERIFIED' && (
              <button
                type="button"
                onClick={() => void handleResendVerification()}
                disabled={resendVerificationMutation.isPending}
                className="mt-2 font-body text-[11px] font-semibold uppercase tracking-[0.1em] text-amber underline underline-offset-4 hover:text-foreground disabled:opacity-50"
              >
                {resendVerificationMutation.isPending
                  ? 'Sending verification...'
                  : 'Resend verification email'}
              </button>
            )}
          </AuthMessage>
        )}

        {resendMessage && (
          <AuthMessage variant="success" title="Verification status">
            {resendMessage}
          </AuthMessage>
        )}

        <AuthInput
          label="Email address"
          type="email"
          autoComplete="email"
          placeholder="analyst@enterprise.com"
          error={errors.email?.message}
          {...register('email')}
        />

        <PasswordInput
          label="Password"
          autoComplete="current-password"
          placeholder="Enter your password"
          error={errors.password?.message}
          {...register('password')}
        />

        <div className="flex items-center justify-between gap-4 pt-1">
          <label className="inline-flex cursor-pointer items-center gap-2.5 text-xs text-foreground-secondary">
            <input
              type="checkbox"
              className="h-4 w-4 border border-[var(--color-border-strong)] bg-background-secondary accent-[#E8913C]"
              {...register('rememberMe')}
            />
            Remember me
          </label>

          <Link
            to={ROUTES.PUBLIC.FORGOT_PASSWORD}
            className="font-body text-xs text-foreground-secondary transition-colors duration-fast hover:text-amber"
          >
            Forgot password?
          </Link>
        </div>

        <AuthButton
          type="submit"
          isLoading={loginMutation.isPending}
          loadingLabel="Signing in..."
        >
          Sign in
        </AuthButton>
      </form>

      <div className="mt-7 border-t border-[var(--color-border)] pt-5 text-center">
        <p className="body-small text-muted">
          Need workspace access?{' '}
          <Link
            to={ROUTES.PUBLIC.REGISTER}
            className="font-medium text-foreground transition-colors duration-fast hover:text-amber"
          >
            Create an account
          </Link>
        </p>
      </div>
    </AuthLayout>
  );
}
