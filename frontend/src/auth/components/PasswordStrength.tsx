interface PasswordStrengthProps {
  readonly password: string;
}

interface PasswordRuleCheck {
  readonly label: string;
  readonly passed: boolean;
}

function evaluatePassword(password: string): {
  score: number;
  label: string;
  checks: readonly PasswordRuleCheck[];
} {
  const checks: PasswordRuleCheck[] = [
    { label: '10+ characters', passed: password.length >= 10 },
    { label: 'Uppercase letter', passed: /[A-Z]/.test(password) },
    { label: 'Lowercase letter', passed: /[a-z]/.test(password) },
    { label: 'Number', passed: /\d/.test(password) },
    { label: 'Special character', passed: /[^A-Za-z0-9]/.test(password) },
  ];

  const passedCount = checks.filter((c) => c.passed).length;
  const label =
    password.length === 0
      ? 'Not entered'
      : passedCount <= 2
        ? 'Weak'
        : passedCount <= 4
          ? 'Moderate'
          : 'Strong';

  return { score: passedCount, label, checks };
}

/**
 * Editorial password strength indicator with restrained hairline segments.
 */
export function PasswordStrength({ password }: PasswordStrengthProps) {
  const { score, label, checks } = evaluatePassword(password);

  return (
    <div className="space-y-2.5 border border-[var(--color-border)] bg-background-secondary/60 p-3">
      <div className="flex items-center justify-between text-[11px]">
        <span className="font-body uppercase tracking-[0.12em] text-muted">
          Password strength
        </span>
        <span
          data-testid="password-strength-label"
          className={`font-mono ${
            score === 5
              ? 'text-teal'
              : score >= 3
                ? 'text-amber'
                : 'text-foreground-secondary'
          }`}
        >
          {label}
        </span>
      </div>

      <div className="grid grid-cols-5 gap-1.5" aria-hidden="true">
        {[1, 2, 3, 4, 5].map((step) => {
          const active = step <= score;
          return (
            <div
              key={step}
              className={`h-1 transition-colors duration-fast ${
                !active
                  ? 'bg-[var(--color-border)]'
                  : score === 5
                    ? 'bg-teal'
                    : 'bg-amber'
              }`}
            />
          );
        })}
      </div>

      <ul className="grid grid-cols-2 gap-x-3 gap-y-1 pt-1">
        {checks.map((rule) => (
          <li
            key={rule.label}
            className={`flex items-center gap-1.5 font-body text-[11px] ${
              rule.passed ? 'text-foreground-secondary' : 'text-muted'
            }`}
          >
            <span
              aria-hidden="true"
              className={`h-1.5 w-1.5 rounded-full ${
                rule.passed ? 'bg-teal' : 'bg-[var(--color-border-strong)]'
              }`}
            />
            {rule.label}
          </li>
        ))}
      </ul>
    </div>
  );
}
