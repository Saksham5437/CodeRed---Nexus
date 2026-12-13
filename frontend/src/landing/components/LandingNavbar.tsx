import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Menu, X } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { BRAND_CONFIG } from '@/constants/brand';
import { LANDING_NAV_ITEMS } from '@/landing/data/landingContent';

/**
 * Fixed 58px editorial navigation bar for the public landing page.
 * Uses translucent obsidian surface, 14px backdrop blur, and hairline bottom rule.
 */
export function LandingNavbar() {
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (!mobileOpen) {
      return;
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setMobileOpen(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [mobileOpen]);

  const handleAnchorClick = (
    event: React.MouseEvent<HTMLAnchorElement>,
    href: string,
  ) => {
    if (!href.startsWith('#')) {
      return;
    }

    const target = document.querySelector(href);
    if (target) {
      event.preventDefault();
      const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      target.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth' });
      setMobileOpen(false);
    }
  };

  return (
    <header className="fixed inset-x-0 top-0 z-50 h-[58px] border-b border-[var(--color-border)] bg-[#0A0C0E]/80 backdrop-blur-[14px]">
      <nav
        aria-label="Primary landing navigation"
        className="mx-auto flex h-full max-w-[var(--layout-max-width)] items-center justify-between px-6 md:px-10"
      >
        <a
          href="#top"
          onClick={(e) => handleAnchorClick(e, '#top')}
          className="font-display text-base font-extrabold tracking-tight text-foreground transition-colors duration-fast hover:text-amber"
        >
          {BRAND_CONFIG.wordmark}
        </a>

        {/* Desktop navigation */}
        <div className="hidden items-center gap-8 md:flex">
          <ul className="flex items-center gap-7">
            {LANDING_NAV_ITEMS.map((item) => (
              <li key={item.href}>
                <a
                  href={item.href}
                  onClick={(e) => handleAnchorClick(e, item.href)}
                  className="font-body text-[11px] font-medium uppercase tracking-[0.12em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
                >
                  {item.label}
                </a>
              </li>
            ))}
          </ul>

          <Link
            to={ROUTES.PUBLIC.REGISTER}
            className="inline-flex items-center gap-2 rounded-full border border-[var(--color-border-strong)] bg-background-secondary px-4 py-1.5 font-body text-[11px] font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
            Get Started
          </Link>
        </div>

        {/* Mobile menu trigger */}
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          aria-expanded={mobileOpen}
          aria-controls="landing-mobile-menu"
          aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
          className="inline-flex h-9 w-9 items-center justify-center border border-[var(--color-border)] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber md:hidden"
        >
          {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
        </button>
      </nav>

      {/* Mobile navigation drawer */}
      {mobileOpen && (
        <div
          id="landing-mobile-menu"
          className="border-b border-[var(--color-border)] bg-[#0A0C0E]/95 px-6 py-6 backdrop-blur-[14px] md:hidden"
        >
          <ul className="flex flex-col gap-4">
            {LANDING_NAV_ITEMS.map((item) => (
              <li key={item.href}>
                <a
                  href={item.href}
                  onClick={(e) => handleAnchorClick(e, item.href)}
                  className="block py-1 font-body text-xs font-medium uppercase tracking-[0.12em] text-foreground-secondary transition-colors duration-fast hover:text-amber"
                >
                  {item.label}
                </a>
              </li>
            ))}
          </ul>

          <div className="mt-5 border-t border-[var(--color-border)] pt-5">
            <Link
              to={ROUTES.PUBLIC.REGISTER}
              onClick={() => setMobileOpen(false)}
              className="inline-flex w-full items-center justify-center gap-2 rounded-full border border-[var(--color-border-strong)] bg-background-secondary px-5 py-2.5 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
            >
              <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
              Get Started
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
