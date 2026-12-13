import { forwardRef, type InputHTMLAttributes, useId } from 'react';
import { cn } from '@/utils/cn';

export interface AuthInputProps extends InputHTMLAttributes<HTMLInputElement> {
  readonly label: string;
  readonly error?: string;
  readonly hint?: string;
}

export const AuthInput = forwardRef<HTMLInputElement, AuthInputProps>(
  ({ label, error, hint, id, className, ...props }, ref) => {
    const generatedId = useId();
    const inputId = id ?? generatedId;
    const errorId = `${inputId}-error`;
    const hintId = `${inputId}-hint`;

    return (
      <div className="space-y-2">
        <label
          htmlFor={inputId}
          className="block font-body text-[11px] font-medium uppercase tracking-[0.12em] text-foreground-secondary"
        >
          {label}
        </label>

        <input
          ref={ref}
          id={inputId}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? errorId : hint ? hintId : undefined}
          className={cn(
            'w-full border bg-background-secondary px-3.5 py-2.5 font-body text-sm text-foreground placeholder:text-muted transition-colors duration-fast focus:outline-none',
            error
              ? 'border-[var(--color-status-error)] focus:border-[var(--color-status-error)]'
              : 'border-[var(--color-border-strong)] focus:border-amber',
            className,
          )}
          {...props}
        />

        {hint && !error && (
          <p id={hintId} className="font-body text-xs text-muted">
            {hint}
          </p>
        )}

        {error && (
          <p
            id={errorId}
            role="alert"
            className="font-body text-xs text-[var(--color-status-error)]"
          >
            {error}
          </p>
        )}
      </div>
    );
  },
);

AuthInput.displayName = 'AuthInput';
