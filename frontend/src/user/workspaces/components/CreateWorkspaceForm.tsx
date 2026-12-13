import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import { AuthMessage } from '@/auth/components/AuthMessage';
import { useCreateWorkspaceMutation } from '@/user/workspaces/hooks/useWorkspaces';
import { ApiClientError } from '@/types/api';

const createWorkspaceSchema = z.object({
  name: z
    .string()
    .trim()
    .min(2, 'Workspace name must be at least 2 characters.')
    .max(120, 'Workspace name cannot exceed 120 characters.'),
  description: z
    .string()
    .trim()
    .max(1000, 'Description cannot exceed 1000 characters.'),
});

type CreateWorkspaceFormValues = z.infer<typeof createWorkspaceSchema>;

interface CreateWorkspaceFormProps {
  readonly onCreated?: () => void;
}

export function CreateWorkspaceForm({ onCreated }: CreateWorkspaceFormProps) {
  const createMutation = useCreateWorkspaceMutation();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CreateWorkspaceFormValues>({
    resolver: zodResolver(createWorkspaceSchema),
    defaultValues: { name: '', description: '' },
  });

  const onSubmit = async (values: CreateWorkspaceFormValues) => {
    await createMutation.mutateAsync(values);
    reset();
    onCreated?.();
  };

  const apiError =
    createMutation.error instanceof ApiClientError ? createMutation.error : null;

  return (
    <form
      onSubmit={handleSubmit(onSubmit)}
      noValidate
      data-testid="create-workspace-form"
      className="space-y-4 border border-[var(--color-border)] bg-background-secondary p-6"
    >
      <div className="border-b border-[var(--color-border)] pb-3">
        <p className="label-kicker text-[10px] text-amber">New Workspace</p>
        <h2 className="heading-section mt-1 text-lg">Create enterprise workspace</h2>
      </div>

      {apiError && (
        <AuthMessage variant="error" title="Creation failed">
          {apiError.message}
        </AuthMessage>
      )}

      <AuthInput
        label="Workspace name"
        placeholder="Core Settlement Systems"
        error={errors.name?.message}
        {...register('name')}
      />

      <div className="space-y-2">
        <label
          htmlFor="ws-description"
          className="block font-body text-[11px] font-medium uppercase tracking-[0.12em] text-foreground-secondary"
        >
          Description
        </label>
        <textarea
          id="ws-description"
          rows={3}
          placeholder="Scope of programs, tables, and rules tracked in this workspace"
          className="w-full border border-[var(--color-border-strong)] bg-background px-3.5 py-2.5 font-body text-sm text-foreground placeholder:text-muted focus:border-amber focus:outline-none"
          {...register('description')}
        />
        {errors.description?.message && (
          <p role="alert" className="font-body text-xs text-[var(--color-status-error)]">
            {errors.description.message}
          </p>
        )}
      </div>

      <AuthButton
        type="submit"
        isLoading={createMutation.isPending}
        loadingLabel="Creating workspace..."
      >
        Create workspace
      </AuthButton>
    </form>
  );
}
