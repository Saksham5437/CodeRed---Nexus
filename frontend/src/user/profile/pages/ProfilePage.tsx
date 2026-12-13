import { useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthMessage } from '@/auth/components/AuthMessage';
import {
  useUpdateProfileMutation,
  useUserProfileQuery,
} from '@/user/profile/hooks/useUserProfile';
import { ApiClientError } from '@/types/api';

const profileSchema = z.object({
  fullName: z.string().trim().min(2, 'Full name must be at least 2 characters.').max(120),
});

type ProfileFormValues = z.infer<typeof profileSchema>;

export function ProfilePage() {
  const { data: profile, isLoading, isError, error } = useUserProfileQuery();
  const updateMutation = useUpdateProfileMutation();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isDirty },
  } = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: { fullName: '' },
  });

  useEffect(() => {
    if (profile) {
      reset({ fullName: profile.full_name });
    }
  }, [profile, reset]);

  const onSubmit = async (values: ProfileFormValues) => {
    await updateMutation.mutateAsync(values.fullName);
  };

  const apiError =
    updateMutation.error instanceof ApiClientError ? updateMutation.error : null;

  return (
    <div className="space-y-8" data-testid="profile-page">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-amber">
          <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
          Account Identity
        </p>
        <h1 className="heading-display-lg mt-3">User Profile</h1>
        <p className="body-regular mt-2 max-w-2xl text-foreground-secondary">
          Review your verified identity metadata and manage your workspace display name.
        </p>
      </div>

      {isLoading && (
        <div className="border border-[var(--color-border)] bg-background-secondary p-6 font-mono text-xs text-muted">
          Loading profile...
        </div>
      )}

      {isError && (
        <AuthMessage variant="error" title="Unable to load profile">
          {error instanceof Error ? error.message : 'Failed to fetch user profile.'}
        </AuthMessage>
      )}

      {profile && (
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          <form
            onSubmit={handleSubmit(onSubmit)}
            noValidate
            className="space-y-5 border border-[var(--color-border)] bg-background-secondary p-6 lg:col-span-6"
          >
            <h2 className="heading-section text-lg">Edit Profile</h2>

            {apiError && (
              <AuthMessage variant="error" title="Update failed">
                {apiError.message}
              </AuthMessage>
            )}

            <AuthInput
              label="Full name"
              error={errors.fullName?.message}
              {...register('fullName')}
            />

            <AuthInput label="Email address" value={profile.email} disabled readOnly />

            <AuthButton
              type="submit"
              disabled={!isDirty}
              isLoading={updateMutation.isPending}
              loadingLabel="Saving profile..."
            >
              Save changes
            </AuthButton>
          </form>

          <dl className="space-y-4 border border-[var(--color-border)] bg-background-secondary p-6 text-xs lg:col-span-6">
            <h2 className="heading-section text-lg">Account Metadata</h2>

            <div className="flex items-center justify-between border-b border-[var(--color-border)] py-3">
              <dt className="text-muted">Verification status</dt>
              <dd
                className={`font-mono uppercase ${
                  profile.is_verified ? 'text-teal' : 'text-amber'
                }`}
              >
                {profile.is_verified ? 'Verified' : 'Unverified'}
              </dd>
            </div>

            <div className="flex items-center justify-between border-b border-[var(--color-border)] py-3">
              <dt className="text-muted">Assigned role</dt>
              <dd className="font-mono uppercase text-foreground">{profile.role}</dd>
            </div>

            <div className="flex items-center justify-between border-b border-[var(--color-border)] py-3">
              <dt className="text-muted">Account created</dt>
              <dd className="font-mono text-foreground-secondary">
                {new Date(profile.created_at).toLocaleDateString()}
              </dd>
            </div>

            <div className="flex items-center justify-between py-2">
              <dt className="text-muted">Last login</dt>
              <dd className="font-mono text-foreground-secondary">
                {profile.last_login_at
                  ? new Date(profile.last_login_at).toLocaleString()
                  : 'First active session'}
              </dd>
            </div>
          </dl>
        </div>
      )}
    </div>
  );
}
