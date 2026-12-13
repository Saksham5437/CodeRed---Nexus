import { forwardRef, type InputHTMLAttributes, useId, useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import { cn } from '@/utils/cn';

export interface PasswordInputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  readonly label: string;
  readonly error?: string;
  readonly hint?: string;
}

export const PasswordInput = forwardRef<HTMLInputElement, PasswordInputProps>(
  ({ label, error, hint, id, className, ...props }, ref) => {
    const [visible, setVisible] = useState(false);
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

        <div className="relative">
          <input
            ref={ref}
            id={inputId}
            type={visible ? 'text' : 'password'}
            aria-invalid={Boolean(error)}
            aria-describedby={error ? errorId : hint ? hintId : undefined}
            className={cn(
              'w-full border bg-background-secondary py-2.5 pl-3.5 pr-11 font-body text-sm text-foreground placeholder:text-muted transition-colors duration-fast focus:outline-none',
              error
                ? 'border-[var(--color-status-error)] focus:border-[var(--color-status-error)]'
                : 'border-[var(--color-border-strong)] focus:border-amber',
              className,
            )}
            {...props}
          />

          <button
            type="button"
            onClick={() => setVisible((prev) => !prev)}
            aria-label={visible ? 'Hide password' : 'Show password'}
            aria-pressed={visible}
            className="absolute inset-y-0 right-0 flex w-10 items-center justify-center text-muted transition-colors duration-fast hover:text-amber focus:outline-none focus-visible:text-amber"
          >
            {visible ? (
              <EyeOff className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Eye className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        </div>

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

PasswordInput.displayName = 'PasswordInput';
