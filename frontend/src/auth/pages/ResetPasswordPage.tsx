import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthLayout } from '@/auth/components/AuthLayout';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { PasswordInput } from '@/auth/components/PasswordInput';
import { PasswordStrength } from '@/auth/components/PasswordStrength';
import { useAuth } from '@/auth/hooks/useAuth';
import {
  type ResetPasswordFormValues,
  resetPasswordSchema,
} from '@/auth/types/auth.types';
import { ApiClientError } from '@/types/api';

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token')?.trim() ?? '';
  const { resetPasswordMutation } = useAuth();
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<ResetPasswordFormValues>({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: {
      newPassword: '',
      confirmPassword: '',
    },
  });

  const watchedPassword = watch('newPassword');

  const onSubmit = async (values: ResetPasswordFormValues) => {
    if (!token) {
      return;
    }
    const res = await resetPasswordMutation.mutateAsync({
      token,
      newPassword: values.newPassword,
      confirmPassword: values.confirmPassword,
    });
    setSuccessMessage(res.message);
  };

  const apiError =
    resetPasswordMutation.error instanceof ApiClientError
      ? resetPasswordMutation.error
      : null;

  return (
    <AuthLayout
      sectionLabel="Credential Rotation"
      heading="Set a new password."
      description="Updating your password rotates your credentials and revokes prior active sessions."
    >
      <div className="border-b border-[var(--color-border)] pb-5">
        <p className="label-kicker text-[10px] text-amber">Single-Use Recovery</p>
        <h2 className="heading-section mt-2 text-2xl">Reset password</h2>
      </div>

      {!token ? (
        <div className="mt-6 space-y-5" data-testid="reset-missing-token">
          <AuthMessage variant="error" title="Missing reset token">
            No recovery token was detected in this link. Request a fresh password reset email to continue.
          </AuthMessage>
          <Link
            to={ROUTES.PUBLIC.FORGOT_PASSWORD}
            className="inline-flex w-full items-center justify-center border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
          >
            Request reset link
          </Link>
        </div>
      ) : successMessage ? (
        <div className="mt-6 space-y-5" data-testid="reset-password-success">
          <AuthMessage variant="success" title="Password updated">
            {successMessage}
          </AuthMessage>
          <Link
            to={ROUTES.PUBLIC.LOGIN}
            className="inline-flex w-full items-center justify-center border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
          >
            Sign in with new password
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-6 space-y-5">
          {apiError && (
            <AuthMessage variant="error" title="Reset failed">
              <p>{apiError.message}</p>
              {apiError.code === 'EXPIRED_RESET_TOKEN' && (
                <Link
                  to={ROUTES.PUBLIC.FORGOT_PASSWORD}
                  className="mt-2 inline-block font-body text-[11px] font-semibold uppercase tracking-[0.1em] text-amber underline underline-offset-4"
                >
                  Request a new reset link
                </Link>
              )}
            </AuthMessage>
          )}

          <PasswordInput
            label="New password"
            autoComplete="new-password"
            placeholder="Minimum 10 characters"
            error={errors.newPassword?.message}
            {...register('newPassword')}
          />

          <PasswordStrength password={watchedPassword ?? ''} />

          <PasswordInput
            label="Confirm new password"
            autoComplete="new-password"
            placeholder="Re-enter your new password"
            error={errors.confirmPassword?.message}
            {...register('confirmPassword')}
          />

          <AuthButton
            type="submit"
            isLoading={resetPasswordMutation.isPending}
            loadingLabel="Updating password..."
          >
            Update password
          </AuthButton>
        </form>
      )}

      <div className="mt-7 border-t border-[var(--color-border)] pt-5 text-center">
        <Link
          to={ROUTES.PUBLIC.LOGIN}
          className="font-body text-xs text-foreground-secondary transition-colors duration-fast hover:text-amber"
        >
          Return to login
        </Link>
      </div>
    </AuthLayout>
  );
}
