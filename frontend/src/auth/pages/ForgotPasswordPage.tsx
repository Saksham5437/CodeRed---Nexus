import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthLayout } from '@/auth/components/AuthLayout';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { useAuth } from '@/auth/hooks/useAuth';
import {
  type ForgotPasswordFormValues,
  forgotPasswordSchema,
} from '@/auth/types/auth.types';
import { ApiClientError } from '@/types/api';

export function ForgotPasswordPage() {
  const { forgotPasswordMutation } = useAuth();
  const [submittedMessage, setSubmittedMessage] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordFormValues>({
    resolver: zodResolver(forgotPasswordSchema),
    defaultValues: { email: '' },
  });

  const onSubmit = async (values: ForgotPasswordFormValues) => {
    const result = await forgotPasswordMutation.mutateAsync(values);
    setSubmittedMessage(result.message);
  };

  const apiError =
    forgotPasswordMutation.error instanceof ApiClientError
      ? forgotPasswordMutation.error
      : null;

  return (
    <AuthLayout
      sectionLabel="Account Recovery"
      heading="Recover access."
      description="Enter your registered work email to initiate a time-limited password reset."
    >
      <div className="border-b border-[var(--color-border)] pb-5">
        <p className="label-kicker text-[10px] text-amber">Password Recovery</p>
        <h2 className="heading-section mt-2 text-2xl">Forgot password</h2>
      </div>

      {submittedMessage ? (
        <div className="mt-6 space-y-5" data-testid="forgot-password-success">
          <AuthMessage variant="success" title="Request processed">
            {submittedMessage}
          </AuthMessage>

          <Link
            to={ROUTES.PUBLIC.LOGIN}
            className="inline-flex w-full items-center justify-center border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
          >
            Return to login
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-6 space-y-5">
          {apiError && (
            <AuthMessage variant="error" title="Request failed">
              {apiError.message}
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
            isLoading={forgotPasswordMutation.isPending}
            loadingLabel="Submitting..."
          >
            Send reset instructions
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
