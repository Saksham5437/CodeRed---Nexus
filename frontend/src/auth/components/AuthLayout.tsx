import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft } from 'lucide-react';
import { ROUTES } from '@/app/config/routes';
import { BRAND_CONFIG } from '@/constants/brand';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';

interface AuthLayoutProps {
  readonly heading: string;
  readonly description: string;
  readonly sectionLabel: string;
  readonly children: ReactNode;
}

function AuthTopologyGraphic() {
  return (
    <div
      aria-hidden="true"
      className="mt-10 border border-[var(--color-border)] bg-background-secondary p-6"
    >
      <div className="mb-4 flex items-center justify-between text-[10px] font-mono uppercase tracking-[0.14em] text-muted">
        <span>TOPOLOGY ACCESS MODEL</span>
        <span className="text-teal">VERIFIED GRAPH</span>
      </div>
      <svg viewBox="0 0 360 110" className="h-auto w-full">
        <line x1="48" y1="55" x2="145" y2="28" stroke="#6C7378" strokeWidth="1" strokeOpacity="0.6" />
        <line x1="48" y1="55" x2="145" y2="82" stroke="#6C7378" strokeWidth="1" strokeOpacity="0.6" />
        <line x1="145" y1="28" x2="245" y2="55" stroke="#E8913C" strokeWidth="1" strokeOpacity="0.75" />
        <line x1="145" y1="82" x2="245" y2="55" stroke="#2E6B72" strokeWidth="1" strokeOpacity="0.85" />
        <line x1="245" y1="55" x2="322" y2="55" stroke="#EDE7DC" strokeWidth="1" strokeOpacity="0.45" />

        <circle cx="48" cy="55" r="7" fill="#0A0C0E" stroke="#EDE7DC" strokeWidth="1.2" />
        <circle cx="145" cy="28" r="6" fill="#0A0C0E" stroke="#E8913C" strokeWidth="1.2" />
        <circle cx="145" cy="82" r="6" fill="#0A0C0E" stroke="#2E6B72" strokeWidth="1.2" />
        <circle cx="245" cy="55" r="7" fill="#0A0C0E" stroke="#EDE7DC" strokeWidth="1.2" />
        <circle cx="322" cy="55" r="5" fill="#0A0C0E" stroke="#E8913C" strokeWidth="1.2" />

        <text x="48" y="76" textAnchor="middle" fill="#9EA5A8" fontSize="8" letterSpacing="0.1em">
          DOMAIN
        </text>
        <text x="145" y="15" textAnchor="middle" fill="#E8913C" fontSize="8" letterSpacing="0.1em">
          SERVICE
        </text>
        <text x="145" y="102" textAnchor="middle" fill="#2E6B72" fontSize="8" letterSpacing="0.1em">
          SCHEMA
        </text>
        <text x="245" y="76" textAnchor="middle" fill="#EDE7DC" fontSize="8" letterSpacing="0.1em">
          GRAPH
        </text>
        <text x="322" y="76" textAnchor="middle" fill="#6C7378" fontSize="8" letterSpacing="0.1em">
          IMPACT
        </text>
      </svg>
    </div>
  );
}

/**
 * Handcrafted two-column editorial authentication shell aligned with the landing design tokens.
 */
export function AuthLayout({
  heading,
  description,
  sectionLabel,
  children,
}: AuthLayoutProps) {
  const prefersReduced = usePrefersReducedMotion();

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="mx-auto grid min-h-screen max-w-[var(--layout-max-width)] grid-cols-1 lg:grid-cols-12">
        {/* Left editorial column */}
        <aside className="flex flex-col justify-between border-b border-[var(--color-border)] px-6 py-8 sm:px-10 lg:col-span-5 lg:border-b-0 lg:border-r lg:py-12">
          <div className="flex items-center justify-between">
            <Link
              to={ROUTES.PUBLIC.HOME}
              className="font-display text-lg font-extrabold tracking-tight text-foreground transition-colors duration-fast hover:text-amber"
            >
              {BRAND_CONFIG.wordmark}
            </Link>

            <Link
              to={ROUTES.PUBLIC.HOME}
              className="inline-flex items-center gap-2 font-body text-[11px] uppercase tracking-[0.12em] text-muted transition-colors duration-fast hover:text-amber"
            >
              <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
              Landing
            </Link>
          </div>

          <div className="my-12 lg:my-0">
            <p className="label-kicker flex items-center gap-2 text-foreground-secondary">
              <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
              {sectionLabel}
            </p>
            <h1 className="heading-display-lg mt-4">{heading}</h1>
            <p className="body-regular mt-4 max-w-md text-foreground-secondary">
              {description}
            </p>

            <div className="hidden md:block">
              <AuthTopologyGraphic />
            </div>
          </div>

          <div className="flex items-center justify-between border-t border-[var(--color-border)] pt-6 text-[10px] font-mono uppercase tracking-[0.14em] text-muted">
            <span>{BRAND_CONFIG.editionLabel}</span>
            <span>RBAC · ARGON2ID</span>
          </div>
        </aside>

        {/* Right form workspace column */}
        <main className="flex items-center justify-center bg-background-secondary/40 px-6 py-12 sm:px-10 lg:col-span-7 lg:py-16">
          <motion.div
            initial={prefersReduced ? { opacity: 1, y: 0 } : { opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={
              prefersReduced
                ? { duration: 0 }
                : { duration: 0.28, ease: [0.22, 1, 0.36, 1] }
            }
            className="w-full max-w-[440px] border border-[var(--color-border)] bg-background p-7 sm:p-10"
          >
            {children}
          </motion.div>
        </main>
      </div>
    </div>
  );
}
