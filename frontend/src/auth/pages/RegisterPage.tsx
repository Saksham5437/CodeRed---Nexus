import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthLayout } from '@/auth/components/AuthLayout';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { PasswordInput } from '@/auth/components/PasswordInput';
import { PasswordStrength } from '@/auth/components/PasswordStrength';
import { useAuth } from '@/auth/hooks/useAuth';
import {
  type RegisterFormValues,
  type RegisterResponseDto,
  registerSchema,
} from '@/auth/types/auth.types';
import { ApiClientError } from '@/types/api';

export function RegisterPage() {
  const { registerMutation, resendVerificationMutation } = useAuth();
  const [registered, setRegistered] = useState<RegisterResponseDto | null>(null);
  const [resendFeedback, setResendFeedback] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      fullName: '',
      email: '',
      password: '',
      confirmPassword: '',
      acceptTerms: false,
    },
  });

  const watchedPassword = watch('password');

  const onSubmit = async (values: RegisterFormValues) => {
    setResendFeedback(null);
    const result = await registerMutation.mutateAsync(values);
    setRegistered(result);
  };

  const handleResend = async () => {
    if (!registered) {
      return;
    }
    const result = await resendVerificationMutation.mutateAsync(registered.email);
    setResendFeedback(result.message);
  };

  const apiError =
    registerMutation.error instanceof ApiClientError ? registerMutation.error : null;

  return (
    <AuthLayout
      sectionLabel="Account Provisioning"
      heading="Create your workspace access."
      description="Start understanding your enterprise systems through connected intelligence."
    >
      <div className="border-b border-[var(--color-border)] pb-5">
        <p className="label-kicker text-[10px] text-teal">Standard User Account</p>
        <h2 className="heading-section mt-2 text-2xl">Register</h2>
      </div>

      {registered ? (
        <div className="mt-6 space-y-5" data-testid="register-success-panel">
          <AuthMessage
            variant={registered.email_dispatched ? 'success' : 'info'}
            title="Account created"
          >
            <p>{registered.message}</p>
            <p className="mt-2 font-mono text-[11px] text-foreground">
              {registered.email}
            </p>
          </AuthMessage>

          {!registered.email_dispatched && (
            <AuthMessage variant="info" title="Email transport status">
              Email delivery is currently unconfigured in this environment. Configure SMTP or `dev_mailbox` on the backend to dispatch verification links.
            </AuthMessage>
          )}

          {resendFeedback && (
            <AuthMessage variant="success">{resendFeedback}</AuthMessage>
          )}

          <div className="space-y-3 pt-2">
            <AuthButton
              type="button"
              variant="secondary"
              isLoading={resendVerificationMutation.isPending}
              loadingLabel="Sending verification..."
              onClick={() => void handleResend()}
            >
              Resend verification email
            </AuthButton>

            <Link
              to={ROUTES.PUBLIC.LOGIN}
              className="inline-flex w-full items-center justify-center border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              Proceed to sign in
            </Link>
          </div>
        </div>
      ) : (
        <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-6 space-y-4">
          {apiError && (
            <AuthMessage variant="error" title="Registration failed">
              {apiError.message}
            </AuthMessage>
          )}

          <AuthInput
            label="Full name"
            type="text"
            autoComplete="name"
            placeholder="Ada Lovelace"
            error={errors.fullName?.message}
            {...register('fullName')}
          />

          <AuthInput
            label="Work email"
            type="email"
            autoComplete="email"
            placeholder="ada@enterprise.com"
            error={errors.email?.message}
            {...register('email')}
          />

          <PasswordInput
            label="Password"
            autoComplete="new-password"
            placeholder="Minimum 10 characters"
            error={errors.password?.message}
            {...register('password')}
          />

          <PasswordStrength password={watchedPassword ?? ''} />

          <PasswordInput
            label="Confirm password"
            autoComplete="new-password"
            placeholder="Re-enter your password"
            error={errors.confirmPassword?.message}
            {...register('confirmPassword')}
          />

          <div className="space-y-1.5 pt-1">
            <label className="flex cursor-pointer items-start gap-2.5 text-xs text-foreground-secondary">
              <input
                type="checkbox"
                className="mt-0.5 h-4 w-4 border border-[var(--color-border-strong)] bg-background-secondary accent-[#E8913C]"
                {...register('acceptTerms')}
              />
              <span>
                I accept the platform terms of service and enterprise data governance policy.
              </span>
            </label>
            {errors.acceptTerms?.message && (
              <p role="alert" className="font-body text-xs text-[var(--color-status-error)]">
                {errors.acceptTerms.message}
              </p>
            )}
          </div>

          <div className="pt-2">
            <AuthButton
              type="submit"
              isLoading={registerMutation.isPending}
              loadingLabel="Creating account..."
            >
              Create account
            </AuthButton>
          </div>
        </form>
      )}

      <div className="mt-7 border-t border-[var(--color-border)] pt-5 text-center">
        <p className="body-small text-muted">
          Already verified?{' '}
          <Link
            to={ROUTES.PUBLIC.LOGIN}
            className="font-medium text-foreground transition-colors duration-fast hover:text-amber"
          >
            Sign in
          </Link>
        </p>
      </div>
    </AuthLayout>
  );
}
