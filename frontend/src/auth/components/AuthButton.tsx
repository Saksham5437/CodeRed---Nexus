import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { Loader2 } from 'lucide-react';
import { cn } from '@/utils/cn';

interface AuthButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  readonly isLoading?: boolean;
  readonly loadingLabel?: string;
  readonly variant?: 'primary' | 'secondary';
  readonly children: ReactNode;
}

export function AuthButton({
  isLoading = false,
  loadingLabel,
  variant = 'primary',
  disabled,
  className,
  children,
  ...props
}: AuthButtonProps) {
  const isDisabled = disabled || isLoading;

  return (
    <button
      disabled={isDisabled}
      className={cn(
        'inline-flex w-full items-center justify-center gap-2.5 border px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] transition-colors duration-fast focus:outline-none focus-visible:border-amber disabled:cursor-not-allowed disabled:opacity-50',
        variant === 'primary'
          ? 'border-foreground bg-foreground text-background hover:border-amber'
          : 'border-[var(--color-border-strong)] bg-transparent text-foreground hover:border-amber hover:text-amber',
        className,
      )}
      {...props}
    >
      {isLoading && <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />}
      <span>{isLoading && loadingLabel ? loadingLabel : children}</span>
    </button>
  );
}
