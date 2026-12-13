import { Component, type ReactNode } from 'react';

interface ErrorBoundaryProps {
  readonly children: ReactNode;
  readonly fallbackTitle?: string;
}

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

/**
 * Catches unexpected runtime errors within route or layout subtrees.
 */
export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  public state: ErrorBoundaryState = {
    hasError: false,
    message: '',
  };

  public static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return {
      hasError: true,
      message: error.message || 'An unexpected rendering error occurred.',
    };
  }

  private handleReset = (): void => {
    this.setState({ hasError: false, message: '' });
  };

  public render(): ReactNode {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          className="mx-auto my-12 max-w-xl border border-[var(--color-status-error)] bg-background-secondary p-8"
        >
          <p className="label-kicker text-[var(--color-status-error)]">
            Runtime Boundary Recovery
          </p>
          <h2 className="heading-section mt-3">
            {this.props.fallbackTitle ?? 'Something went wrong loading this view.'}
          </h2>
          <p className="body-small mt-3 text-foreground-secondary">{this.state.message}</p>
          <button
            type="button"
            onClick={this.handleReset}
            className="mt-6 border border-[var(--color-border-strong)] px-4 py-2 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
          >
            Retry View
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
