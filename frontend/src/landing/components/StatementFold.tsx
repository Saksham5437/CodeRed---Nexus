import { useRef } from 'react';
import { motion, useScroll, useTransform } from 'framer-motion';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';
import statementLatticeImg from '@/assets/statement-lattice.jpg';
import { useSectionReveal } from '@/landing/animations/useSectionReveal';
import { STATEMENT_CONTENT } from '@/landing/data/landingContent';

/**
 * SECTION 02 — STATEMENT FOLD
 * Full-height editorial statement with oversized outlined numeral and scroll-reactive circular photograph.
 */
export function StatementFold() {
  const sectionRef = useRef<HTMLElement>(null);
  const prefersReduced = usePrefersReducedMotion();
  const reveal = useSectionReveal(0.05);

  const { scrollYProgress } = useScroll({
    target: sectionRef,
    offset: ['start end', 'end start'],
  });

  const imageY = useTransform(scrollYProgress, [0, 1], [-40, 40]);
  const imageRotate = useTransform(scrollYProgress, [0, 1], [-8, 12]);

  return (
    <section
      id="platform"
      ref={sectionRef}
      aria-labelledby="statement-heading"
      className="relative flex min-h-screen items-center overflow-x-clip border-t border-[var(--color-border)] bg-background py-28 md:py-36"
    >
      {/* Circular photographic element partially cropped outside the right edge */}
      <motion.div
        aria-hidden="true"
        style={prefersReduced ? undefined : { y: imageY, rotate: imageRotate }}
        className="pointer-events-none absolute -right-32 top-1/2 z-0 h-[320px] w-[320px] -translate-y-1/2 overflow-hidden rounded-full border border-[var(--color-border-strong)] opacity-35 will-change-transform sm:-right-28 sm:h-[460px] sm:w-[460px] sm:opacity-45 lg:-right-24 lg:h-[580px] lg:w-[580px]"
      >
        <img
          src={statementLatticeImg}
          alt=""
          className="h-full w-full object-cover grayscale contrast-125"
        />
        <div className="absolute inset-0 bg-background/35" />
      </motion.div>

      <div className="relative z-10 mx-auto w-full max-w-[var(--layout-max-width)] px-6 md:px-10">
        <motion.div
          initial={reveal.initial}
          whileInView={reveal.whileInView}
          viewport={reveal.viewport}
          transition={reveal.transition}
          className="max-w-4xl"
        >
          <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-6">
            <span className="label-kicker flex items-center gap-2.5 text-foreground-secondary">
              <span className="h-1.5 w-1.5 rounded-full bg-amber" aria-hidden="true" />
              {STATEMENT_CONTENT.label}
            </span>

            <span
              aria-hidden="true"
              className="font-display select-none text-5xl font-extrabold leading-none sm:text-7xl"
              style={{
                color: 'transparent',
                WebkitTextStroke: '1px rgba(237, 231, 220, 0.24)',
              }}
            >
              {STATEMENT_CONTENT.indexNumeral}
            </span>
          </div>

          <h2
            id="statement-heading"
            className="font-display mt-12 text-4xl font-bold leading-[1.08] tracking-tight text-foreground sm:text-5xl md:text-6xl lg:text-[4.25rem]"
          >
            {STATEMENT_CONTENT.leadingText}{' '}
            <span className="text-amber">{STATEMENT_CONTENT.highlightedPhrase}</span>{' '}
            {STATEMENT_CONTENT.trailingText}
          </h2>

          <p className="body-regular mt-10 max-w-xl text-foreground-secondary">
            {STATEMENT_CONTENT.caption}
          </p>
        </motion.div>
      </div>
    </section>
  );
}
