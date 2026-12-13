import { useEffect } from 'react';
import { X } from 'lucide-react';
import { useUserUiStore } from '@/user/shared/userUiStore';

export function HelpDialog() {
  const helpOpen = useUserUiStore((state) => state.helpOpen);
  const setHelpOpen = useUserUiStore((state) => state.setHelpOpen);

  useEffect(() => {
    if (!helpOpen) {
      return;
    }
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setHelpOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [helpOpen, setHelpOpen]);

  if (!helpOpen) {
    return null;
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="help-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-[4px]"
    >
      <div className="w-full max-w-lg border border-[var(--color-border-strong)] bg-background-secondary p-6 sm:p-8">
        <div className="flex items-start justify-between border-b border-[var(--color-border)] pb-4">
          <div>
            <p className="label-kicker text-[10px] text-teal">Workspace Guide</p>
            <h2 id="help-dialog-title" className="heading-section mt-1 text-xl">
              Navigation & Shortcuts
            </h2>
          </div>
          <button
            type="button"
            onClick={() => setHelpOpen(false)}
            aria-label="Close help dialog"
            className="inline-flex h-8 w-8 items-center justify-center border border-[var(--color-border)] text-muted transition-colors duration-fast hover:border-amber hover:text-amber"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-5 space-y-5 text-xs text-foreground-secondary">
          <div className="space-y-2">
            <p className="font-body font-semibold uppercase tracking-[0.1em] text-foreground">
              Keyboard Shortcuts
            </p>
            <ul className="space-y-2 border border-[var(--color-border)] bg-background p-4">
              <li className="flex items-center justify-between">
                <span>Open Global Search</span>
                <kbd className="border border-[var(--color-border-strong)] px-2 py-0.5 font-mono text-[11px] text-amber">
                  Ctrl + K
                </kbd>
              </li>
              <li className="flex items-center justify-between">
                <span>Close active modal or panel</span>
                <kbd className="border border-[var(--color-border-strong)] px-2 py-0.5 font-mono text-[11px] text-foreground">
                  Esc
                </kbd>
              </li>
            </ul>
          </div>

          <div className="space-y-1.5">
            <p className="font-body font-semibold uppercase tracking-[0.1em] text-foreground">
              Getting Started
            </p>
            <p className="leading-relaxed">
              Create or activate a workspace under <strong>Workspaces</strong> to organize enterprise graph sources, activity logs, and future Neo4j + AI queries.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
