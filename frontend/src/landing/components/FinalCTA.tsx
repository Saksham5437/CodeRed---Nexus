import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight } from 'lucide-react';
import { useSectionReveal } from '@/landing/animations/useSectionReveal';
import { FINAL_CTA_CONTENT } from '@/landing/data/landingContent';

/**
 * SECTION 06 — FINAL CALL TO ACTION
 * Restrained closing editorial headline with opposing-edge action buttons.
 */
export function FinalCTA() {
  const reveal = useSectionReveal(0.05);

  return (
    <section
      id="about"
      aria-labelledby="final-cta-heading"
      className="border-t border-[var(--color-border)] bg-background-secondary py-28 md:py-36"
    >
      <div className="mx-auto max-w-[var(--layout-max-width)] px-6 md:px-10">
        <motion.div
          initial={reveal.initial}
          whileInView={reveal.whileInView}
          viewport={reveal.viewport}
          transition={reveal.transition}
          className="flex flex-col justify-between gap-12 lg:flex-row lg:items-end"
        >
          <div className="max-w-3xl">
            <p className="label-kicker flex items-center gap-2.5 text-foreground-secondary">
              <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
              {FINAL_CTA_CONTENT.label}
            </p>
            <h2
              id="final-cta-heading"
              className="heading-display-xl mt-5 text-4xl sm:text-5xl md:text-6xl"
            >
              {FINAL_CTA_CONTENT.headline}
            </h2>
            <p className="body-regular mt-6 text-foreground-secondary">
              {FINAL_CTA_CONTENT.supportingLine}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-4 lg:justify-end">
            <Link
              to={FINAL_CTA_CONTENT.primaryButton.to}
              className="inline-flex items-center gap-2.5 border border-foreground bg-foreground px-6 py-3.5 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              {FINAL_CTA_CONTENT.primaryButton.label}
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>

            <Link
              to={FINAL_CTA_CONTENT.secondaryButton.to}
              className="inline-flex items-center gap-2 border border-[var(--color-border-strong)] px-6 py-3.5 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
            >
              {FINAL_CTA_CONTENT.secondaryButton.label}
            </Link>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
