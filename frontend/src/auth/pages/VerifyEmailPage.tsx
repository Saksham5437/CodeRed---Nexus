import { useEffect, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Loader2 } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthLayout } from '@/auth/components/AuthLayout';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { useAuth } from '@/auth/hooks/useAuth';
import {
  type ResendVerificationFormValues,
  resendVerificationSchema,
} from '@/auth/types/auth.types';
import { ApiClientError } from '@/types/api';

export function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token')?.trim() ?? '';
  const { verifyEmailMutation, resendVerificationMutation } = useAuth();
  const triggeredTokenRef = useRef<string | null>(null);
  const [resendStatus, setResendStatus] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ResendVerificationFormValues>({
    resolver: zodResolver(resendVerificationSchema),
    defaultValues: { email: '' },
  });

  useEffect(() => {
    if (!token || triggeredTokenRef.current === token) {
      return;
    }
    triggeredTokenRef.current = token;
    verifyEmailMutation.mutate(token);
  }, [token, verifyEmailMutation]);

  const onResendSubmit = async (values: ResendVerificationFormValues) => {
    const result = await resendVerificationMutation.mutateAsync(values.email);
    setResendStatus(result.message);
  };

  const verifyError =
    verifyEmailMutation.error instanceof ApiClientError
      ? verifyEmailMutation.error
      : null;

  return (
    <AuthLayout
      sectionLabel="Email Confirmation"
      heading="Verify your address."
      description="Confirming your work email activates workspace access for your account."
    >
      <div className="border-b border-[var(--color-border)] pb-5">
        <p className="label-kicker text-[10px] text-teal">Account Verification</p>
        <h2 className="heading-section mt-2 text-2xl">Verify email</h2>
      </div>

      <div className="mt-6 space-y-5">
        {token && verifyEmailMutation.isPending && (
          <div className="flex items-center gap-3 border border-[var(--color-border)] bg-background-secondary p-4 text-xs text-foreground-secondary">
            <Loader2 className="h-4 w-4 animate-spin text-amber" aria-hidden="true" />
            <span>Validating verification token...</span>
          </div>
        )}

        {verifyEmailMutation.isSuccess && (
          <div className="space-y-5" data-testid="verify-email-success">
            <AuthMessage variant="success" title="Email verified">
              {verifyEmailMutation.data.message}
            </AuthMessage>

            <Link
              to={ROUTES.PUBLIC.LOGIN}
              className="inline-flex w-full items-center justify-center border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              Sign in to workspace
            </Link>
          </div>
        )}

        {verifyError && (
          <AuthMessage
            variant="error"
            title={
              verifyError.code === 'EXPIRED_VERIFICATION_TOKEN'
                ? 'Verification link expired'
                : 'Verification failed'
            }
          >
            {verifyError.message}
          </AuthMessage>
        )}

        {(!token || verifyError) && (
          <form onSubmit={handleSubmit(onResendSubmit)} noValidate className="space-y-4">
            {!token && (
              <AuthMessage variant="info" title="No verification token provided">
                Enter your registered work email below to request a new verification link.
              </AuthMessage>
            )}

            {resendStatus && (
              <AuthMessage variant="success" title="Verification request">
                {resendStatus}
              </AuthMessage>
            )}

            <AuthInput
              label="Work email"
              type="email"
              autoComplete="email"
              placeholder="analyst@enterprise.com"
              error={errors.email?.message}
              {...register('email')}
            />

            <AuthButton
              type="submit"
              isLoading={resendVerificationMutation.isPending}
              loadingLabel="Sending..."
            >
              Resend verification email
            </AuthButton>
          </form>
        )}
      </div>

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
