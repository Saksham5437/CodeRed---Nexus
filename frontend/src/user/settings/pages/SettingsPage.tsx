import { Link } from 'react-router-dom';
import { ROUTES } from '@/app/config/routes';
import { AuthMessage } from '@/auth/components/AuthMessage';
import {
  useRevokeSessionMutation,
  useUpdatePreferencesMutation,
  useUserPreferencesQuery,
  useUserSessionsQuery,
} from '@/user/profile/hooks/useUserProfile';

export function SettingsPage() {
  const { data: prefs, isLoading: prefsLoading, isError: prefsError } = useUserPreferencesQuery();
  const updatePrefs = useUpdatePreferencesMutation();

  const { data: sessions, isLoading: sessionsLoading } = useUserSessionsQuery();
  const revokeSession = useRevokeSessionMutation();

  return (
    <div className="space-y-8" data-testid="settings-page">
      <div className="border-b border-[var(--color-border)] pb-6">
        <p className="label-kicker flex items-center gap-2 text-teal">
          <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
          Workspace Configuration
        </p>
        <h1 className="heading-display-lg mt-3">Settings</h1>
        <p className="body-regular mt-2 max-w-2xl text-foreground-secondary">
          Manage notification preferences, display density, and active authentication sessions.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Account & Notification Preferences */}
        <section className="space-y-5 border border-[var(--color-border)] bg-background-secondary p-6 lg:col-span-6">
          <div className="border-b border-[var(--color-border)] pb-3">
            <h2 className="heading-section text-lg">Notification & Account Preferences</h2>
          </div>

          {prefsLoading && (
            <p className="font-mono text-xs text-muted">Loading preferences...</p>
          )}
          {prefsError && (
            <AuthMessage variant="error">Unable to load preferences.</AuthMessage>
          )}

          {prefs && (
            <div className="space-y-4 text-xs">
              <label className="flex cursor-pointer items-center justify-between gap-4 border border-[var(--color-border)] bg-background p-4">
                <div>
                  <p className="font-medium text-foreground">Security alerts</p>
                  <p className="mt-0.5 text-muted">
                    Receive alerts for password changes and session revocations.
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={prefs.notify_security_alerts}
                  disabled={updatePrefs.isPending}
                  onChange={(e) =>
                    updatePrefs.mutate({ notify_security_alerts: e.target.checked })
                  }
                  className="h-4 w-4 accent-[#E8913C]"
                />
              </label>

              <label className="flex cursor-pointer items-center justify-between gap-4 border border-[var(--color-border)] bg-background p-4">
                <div>
                  <p className="font-medium text-foreground">Workspace events</p>
                  <p className="mt-0.5 text-muted">
                    Generate notifications when workspaces are created or updated.
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={prefs.notify_workspace_events}
                  disabled={updatePrefs.isPending}
                  onChange={(e) =>
                    updatePrefs.mutate({ notify_workspace_events: e.target.checked })
                  }
                  className="h-4 w-4 accent-[#E8913C]"
                />
              </label>

              <label className="flex cursor-pointer items-center justify-between gap-4 border border-[var(--color-border)] bg-background p-4">
                <div>
                  <p className="font-medium text-foreground">Compact table density</p>
                  <p className="mt-0.5 text-muted">
                    Prefer tighter vertical spacing across activity and list tables.
                  </p>
                </div>
                <input
                  type="checkbox"
                  checked={prefs.compact_density}
                  disabled={updatePrefs.isPending}
                  onChange={(e) =>
                    updatePrefs.mutate({ compact_density: e.target.checked })
                  }
                  className="h-4 w-4 accent-[#E8913C]"
                />
              </label>
            </div>
          )}

          <div className="border-t border-[var(--color-border)] pt-4">
            <p className="label-kicker text-[10px]">Appearance</p>
            <p className="body-small mt-1.5 text-foreground-secondary">
              Enterprise Obsidian (`#0A0C0E`) is locked as the canonical visual system across all views.
            </p>
          </div>
        </section>

        {/* Security & Session Management */}
        <section className="space-y-5 border border-[var(--color-border)] bg-background-secondary p-6 lg:col-span-6">
          <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-3">
            <h2 className="heading-section text-lg">Security & Sessions</h2>
            <Link
              to={ROUTES.PUBLIC.FORGOT_PASSWORD}
              className="font-body text-[11px] uppercase tracking-[0.1em] text-amber hover:text-foreground"
            >
              Reset password
            </Link>
          </div>

          {sessionsLoading ? (
            <p className="font-mono text-xs text-muted">Loading active sessions...</p>
          ) : !sessions || sessions.length === 0 ? (
            <p className="body-small text-muted">No session records found.</p>
          ) : (
            <ul className="divide-y divide-[var(--color-border)] border border-[var(--color-border)] bg-background">
              {sessions.map((session) => {
                const isRevoked = Boolean(session.revoked_at);
                return (
                  <li
                    key={session.id}
                    className="flex items-center justify-between gap-4 px-4 py-3 text-xs"
                  >
                    <div>
                      <p className="font-mono text-foreground">
                        Session {session.id.slice(0, 8)}
                        {session.is_current && (
                          <span className="ml-2 text-amber">(Current)</span>
                        )}
                      </p>
                      <p className="mt-0.5 font-mono text-[10px] text-muted">
                        Created {new Date(session.created_at).toLocaleString()}
                      </p>
                    </div>

                    {isRevoked ? (
                      <span className="font-mono text-[10px] uppercase text-muted">
                        Revoked
                      </span>
                    ) : (
                      <button
                        type="button"
                        onClick={() => revokeSession.mutate(session.id)}
                        disabled={revokeSession.isPending}
                        className="border border-[var(--color-border)] px-2.5 py-1 font-body text-[10px] uppercase tracking-[0.1em] text-foreground-secondary transition-colors duration-fast hover:border-[var(--color-status-error)] hover:text-[var(--color-status-error)]"
                      >
                        Revoke
                      </button>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
