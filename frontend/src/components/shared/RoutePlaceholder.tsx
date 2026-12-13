interface RoutePlaceholderProps {
  readonly domain: 'public' | 'user' | 'admin';
  readonly title: string;
  readonly path: string;
}

/**
 * Minimal architectural route boundary marker for Phase 01 initialization.
 * Replaced by actual domain pages in subsequent phases.
 */
export function RoutePlaceholder({ domain, title, path }: RoutePlaceholderProps) {
  return (
    <main
      data-testid="route-placeholder"
      data-domain={domain}
      className="mx-auto flex min-h-screen max-w-[var(--layout-max-width)] flex-col justify-center px-8 py-16"
    >
      <div className="hairline-border bg-background-secondary p-8">
        <p className="label-kicker text-amber">Phase 01 · {domain} route boundary</p>
        <h1 className="heading-display-lg mt-3">{title}</h1>
        <p className="body-small mt-2 font-mono text-muted">{path}</p>
      </div>
    </main>
  );
}
