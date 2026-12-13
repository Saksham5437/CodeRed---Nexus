import { Link } from 'react-router-dom';
import { BRAND_CONFIG } from '@/constants/brand';
import { FINAL_CTA_CONTENT } from '@/landing/data/landingContent';

/**
 * Fine-print editorial footer strip followed by an oversized edge-cropped product wordmark.
 */
export function LandingFooter() {
  const { footerStrip } = FINAL_CTA_CONTENT;

  const handleAnchorClick = (
    event: React.MouseEvent<HTMLAnchorElement>,
    href: string,
  ) => {
    const target = document.querySelector(href);
    if (target) {
      event.preventDefault();
      const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      target.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth' });
    }
  };

  return (
    <footer className="overflow-hidden border-t border-[var(--color-border)] bg-background pt-10">
      <div className="mx-auto flex max-w-[var(--layout-max-width)] flex-col items-start justify-between gap-6 px-6 pb-12 text-xs text-muted sm:flex-row sm:items-center md:px-10">
        <div className="flex flex-wrap items-center gap-3">
          <span className="font-mono uppercase tracking-[0.12em] text-foreground-secondary">
            {footerStrip.problemStatement}
          </span>
          <span aria-hidden="true" className="text-amber">
            /
          </span>
          <span className="font-mono uppercase tracking-[0.12em] text-muted">
            {footerStrip.eventTag}
          </span>
        </div>

        <nav aria-label="Footer navigation" className="flex flex-wrap items-center gap-6">
          {footerStrip.links.map((item) =>
            'to' in item ? (
              <Link
                key={item.label}
                to={item.to}
                className="font-body text-[11px] uppercase tracking-[0.12em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
              >
                {item.label}
              </Link>
            ) : (
              <a
                key={item.label}
                href={item.href}
                onClick={(e) => handleAnchorClick(e, item.href)}
                className="font-body text-[11px] uppercase tracking-[0.12em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
              >
                {item.label}
              </a>
            ),
          )}
        </nav>
      </div>

      {/* Full-width oversized product wordmark naturally cropped at the bottom edge */}
      <div
        aria-hidden="true"
        className="w-full select-none overflow-hidden border-t border-[var(--color-border-subtle)] pt-4"
      >
        <p className="font-display w-full text-center text-[21vw] font-extrabold leading-[0.78] tracking-[-0.04em] text-foreground/10 -mb-[0.08em]">
          {BRAND_CONFIG.wordmark}
        </p>
      </div>
    </footer>
  );
}
