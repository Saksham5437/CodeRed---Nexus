import type { WorkspaceDto } from '@/user/types/user.types';

interface WelcomeSectionProps {
  readonly firstName: string;
  readonly activeWorkspace: WorkspaceDto | null;
}

export function WelcomeSection({ firstName, activeWorkspace }: WelcomeSectionProps) {
  return (
    <section
      aria-labelledby="dashboard-welcome-heading"
      className="border-b border-[var(--color-border)] pb-8"
    >
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="label-kicker flex items-center gap-2 text-foreground-secondary">
          <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
          Welcome back, {firstName}
        </p>

        <span className="border border-[var(--color-border)] bg-background-secondary px-3 py-1 font-mono text-[11px] text-foreground-secondary">
          {activeWorkspace
            ? `Workspace: ${activeWorkspace.name}`
            : 'No active workspace'}
        </span>
      </div>

      <h1 id="dashboard-welcome-heading" className="heading-display-lg mt-4">
        Your systems, connected.
      </h1>

      <p className="body-regular mt-3 max-w-2xl text-foreground-secondary">
        Explore relationships, understand dependencies and discover what connects your enterprise systems.
      </p>
    </section>
  );
}
