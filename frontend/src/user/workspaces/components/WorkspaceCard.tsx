import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Archive, Check, Edit3, ExternalLink } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { AuthButton } from '@/auth/components/AuthButton';
import { AuthInput } from '@/auth/components/AuthInput';
import type { WorkspaceDto } from '@/user/types/user.types';
import {
  useActivateWorkspaceMutation,
  useArchiveWorkspaceMutation,
  useUpdateWorkspaceMutation,
} from '@/user/workspaces/hooks/useWorkspaces';

const editSchema = z.object({
  name: z.string().trim().min(2, 'Name must be at least 2 characters.').max(120),
  description: z.string().trim().max(1000),
});

type EditFormValues = z.infer<typeof editSchema>;

interface WorkspaceCardProps {
  readonly workspace: WorkspaceDto;
}

export function WorkspaceCard({ workspace }: WorkspaceCardProps) {
  const navigate = useNavigate();
  const [editing, setEditing] = useState(false);
  const [confirmArchive, setConfirmArchive] = useState(false);

  const activateMutation = useActivateWorkspaceMutation();
  const updateMutation = useUpdateWorkspaceMutation();
  const archiveMutation = useArchiveWorkspaceMutation();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<EditFormValues>({
    resolver: zodResolver(editSchema),
    defaultValues: {
      name: workspace.name,
      description: workspace.description,
    },
  });

  const handleOpen = async () => {
    if (!workspace.is_active_context) {
      await activateMutation.mutateAsync(workspace.id);
    }
    navigate(ROUTES.USER.DASHBOARD);
  };

  const onSaveEdit = async (values: EditFormValues) => {
    await updateMutation.mutateAsync({ id: workspace.id, input: values });
    setEditing(false);
  };

  return (
    <article
      data-testid={`workspace-card-${workspace.id}`}
      className={`border bg-background-secondary p-6 ${
        workspace.is_active_context
          ? 'border-amber/70'
          : 'border-[var(--color-border)]'
      }`}
    >
      {editing ? (
        <form onSubmit={handleSubmit(onSaveEdit)} noValidate className="space-y-4">
          <AuthInput
            label="Workspace name"
            error={errors.name?.message}
            {...register('name')}
          />
          <div className="space-y-2">
            <label className="block font-body text-[11px] font-medium uppercase tracking-[0.12em] text-foreground-secondary">
              Description
            </label>
            <textarea
              rows={3}
              className="w-full border border-[var(--color-border-strong)] bg-background px-3.5 py-2.5 font-body text-sm text-foreground focus:border-amber focus:outline-none"
              {...register('description')}
            />
          </div>
          <div className="flex flex-wrap gap-3">
            <AuthButton
              type="submit"
              className="w-auto"
              isLoading={updateMutation.isPending}
              loadingLabel="Saving..."
            >
              Save changes
            </AuthButton>
            <AuthButton
              type="button"
              variant="secondary"
              className="w-auto"
              onClick={() => setEditing(false)}
            >
              Cancel
            </AuthButton>
          </div>
        </form>
      ) : (
        <div className="flex flex-col justify-between gap-6">
          <div>
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--color-border)] pb-4">
              <div className="flex items-center gap-2.5">
                <h3 className="heading-section text-lg">{workspace.name}</h3>
                {workspace.is_active_context && (
                  <span className="border border-amber/60 px-2 py-0.5 font-mono text-[10px] uppercase tracking-[0.12em] text-amber">
                    Active
                  </span>
                )}
              </div>

              <span className="font-mono text-[11px] uppercase text-teal">
                {workspace.graph_status}
              </span>
            </div>

            <p className="body-small mt-4 text-foreground-secondary">
              {workspace.description || 'No description provided.'}
            </p>

            <dl className="mt-5 grid grid-cols-2 gap-3 border-t border-[var(--color-border)] pt-4 text-xs sm:grid-cols-3">
              <div>
                <dt className="text-muted">Owner</dt>
                <dd className="mt-0.5 font-body text-foreground-secondary">
                  {workspace.owner_name}
                </dd>
              </div>
              <div>
                <dt className="text-muted">Created</dt>
                <dd className="mt-0.5 font-mono text-foreground-secondary">
                  {new Date(workspace.created_at).toLocaleDateString()}
                </dd>
              </div>
              <div>
                <dt className="text-muted">Data sources</dt>
                <dd className="mt-0.5 font-mono text-foreground-secondary">
                  {workspace.data_source_status}
                </dd>
              </div>
            </dl>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[var(--color-border)] pt-4">
            <div className="flex flex-wrap items-center gap-2.5">
              <button
                type="button"
                onClick={() => void handleOpen()}
                disabled={activateMutation.isPending}
                className="inline-flex items-center gap-2 border border-foreground bg-foreground px-3.5 py-2 font-body text-[11px] font-semibold uppercase tracking-[0.1em] text-background transition-colors duration-fast hover:border-amber"
              >
                <ExternalLink className="h-3 w-3" aria-hidden="true" />
                Open
              </button>

              {!workspace.is_active_context && (
                <button
                  type="button"
                  onClick={() => activateMutation.mutate(workspace.id)}
                  disabled={activateMutation.isPending}
                  className="inline-flex items-center gap-1.5 border border-[var(--color-border-strong)] px-3 py-2 font-body text-[11px] uppercase tracking-[0.1em] text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
                >
                  <Check className="h-3 w-3" aria-hidden="true" />
                  Set Active
                </button>
              )}

              <button
                type="button"
                onClick={() => setEditing(true)}
                className="inline-flex items-center gap-1.5 border border-[var(--color-border)] px-3 py-2 font-body text-[11px] uppercase tracking-[0.1em] text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
              >
                <Edit3 className="h-3 w-3" aria-hidden="true" />
                Edit
              </button>
            </div>

            {confirmArchive ? (
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => archiveMutation.mutate(workspace.id)}
                  disabled={archiveMutation.isPending}
                  className="border border-[var(--color-status-error)] px-3 py-1.5 font-body text-[11px] uppercase tracking-[0.1em] text-[var(--color-status-error)]"
                >
                  Confirm Archive
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmArchive(false)}
                  className="font-body text-[11px] text-muted hover:text-foreground"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setConfirmArchive(true)}
                className="inline-flex items-center gap-1.5 font-body text-[11px] uppercase tracking-[0.1em] text-muted transition-colors duration-fast hover:text-[var(--color-status-error)]"
              >
                <Archive className="h-3.5 w-3.5" aria-hidden="true" />
                Archive
              </button>
            )}
          </div>
        </div>
      )}
    </article>
  );
}
