import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, ChevronDown } from 'lucide-react';
import heroInfrastructureImg from '@/assets/hero-infrastructure.jpg';
import { BRAND_CONFIG } from '@/constants/brand';
import { usePortalScroll } from '@/landing/animations/usePortalScroll';
import { PortalPanels } from '@/landing/components/PortalPanels';
import { PortalTitle } from '@/landing/components/PortalTitle';
import { HERO_CONTENT } from '@/landing/data/landingContent';

/**
 * SECTION 01 — PORTAL HERO
 * Sticky 2.5-viewport-height scroll stage with strictly layered portal reveal.
 */
export function PortalHero() {
  const containerRef = useRef<HTMLElement>(null);
  const [isCompactViewport, setIsCompactViewport] = useState(false);

  useEffect(() => {
    const mediaQuery = window.matchMedia('(max-width: 767px)');
    const updateMatch = () => setIsCompactViewport(mediaQuery.matches);
    updateMatch();
    mediaQuery.addEventListener('change', updateMatch);
    return () => mediaQuery.removeEventListener('change', updateMatch);
  }, []);

  const portal = usePortalScroll(containerRef, isCompactViewport);

  const handleSecondaryClick = (event: React.MouseEvent<HTMLAnchorElement>) => {
    const target = document.querySelector(HERO_CONTENT.secondaryCta.href);
    if (target) {
      event.preventDefault();
      target.scrollIntoView({ behavior: portal.isReducedMotion ? 'auto' : 'smooth' });
    }
  };

  return (
    <section
      id="top"
      ref={containerRef}
      aria-label="Portal Hero"
      data-testid="portal-hero"
      className={
        portal.isReducedMotion
          ? 'relative min-h-screen w-full'
          : 'relative h-[185vh] w-full md:h-[250vh]'
      }
    >
      <div className="sticky top-0 h-screen w-full overflow-hidden bg-background">
        {/* Layer 1: Full-bleed photographic background */}
        <motion.div
          style={portal.isReducedMotion ? undefined : { scale: portal.backgroundScale }}
          className="absolute inset-0 z-0 will-change-transform"
        >
          <img
            src={heroInfrastructureImg}
            alt="Enterprise data center structural corridor"
            className="h-full w-full object-cover object-center grayscale contrast-125"
          />
        </motion.div>

        {/* Layer 2: Subtle duotone overlay using teal and amber */}
        <motion.div
          aria-hidden="true"
          style={portal.isReducedMotion ? { opacity: 0.4 } : { opacity: portal.duotoneOpacity }}
          className="pointer-events-none absolute inset-0 z-[5] mix-blend-color"
        >
          <div className="absolute inset-y-0 left-0 w-1/2 bg-teal/70" />
          <div className="absolute inset-y-0 right-0 w-1/2 bg-amber/55" />
        </motion.div>

        {/* Layer 3: Radial darkening veil */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 z-10"
          style={{
            background:
              'radial-gradient(circle at 50% 48%, rgba(10, 12, 14, 0.34) 0%, rgba(10, 12, 14, 0.8) 70%, rgba(10, 12, 14, 0.96) 100%)',
          }}
        />

        {/* Layer 4: Two opaque parting panels */}
        <PortalPanels
          leftPanelX={portal.leftPanelX}
          rightPanelX={portal.rightPanelX}
          seamOpacity={portal.seamOpacity}
          isReducedMotion={portal.isReducedMotion}
        />

        {/* Layer 5: Two small accent dots traveling toward opposite edges */}
        {!portal.isReducedMotion && (
          <motion.div
            aria-hidden="true"
            style={{ opacity: portal.dotsOpacity }}
            className="pointer-events-none absolute inset-0 z-30 flex items-center justify-center"
          >
            <motion.span
              style={{ x: portal.leftDotX }}
              className="h-2 w-2 rounded-full bg-amber will-change-transform"
            />
            <motion.span
              style={{ x: portal.rightDotX }}
              className="h-2 w-2 rounded-full bg-teal will-change-transform"
            />
          </motion.div>
        )}

        {/* Layer 6 & Content: Corner metadata, split wordmark, and hero actions */}
        <div className="relative z-40 mx-auto flex h-full max-w-[var(--layout-max-width)] flex-col justify-between px-6 pb-8 pt-[78px] md:px-10 md:pb-12">
          {/* Top corner metadata */}
          <div className="flex items-center justify-between text-[10px] font-medium uppercase tracking-[0.16em] text-muted">
            <span className="flex items-center gap-2">
              <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
              {HERO_CONTENT.cornerMeta.topLeft}
            </span>
            <span className="hidden sm:inline">{BRAND_CONFIG.editionLabel}</span>
          </div>

          {/* Center stage: Split wordmark + revealed editorial copy */}
          <div className="mx-auto flex max-w-3xl flex-col items-center text-center">
            <PortalTitle
              scale={portal.wordmarkScale}
              letterSpacing={portal.wordmarkLetterSpacing}
              leftX={portal.leftWordmarkX}
              rightX={portal.rightWordmarkX}
              isReducedMotion={portal.isReducedMotion}
            />

            <motion.div
              data-testid="portal-hero-copy"
              style={
                portal.isReducedMotion
                  ? { opacity: 1, y: 0 }
                  : { opacity: portal.contentOpacity, y: portal.contentY }
              }
              className="mt-8 flex flex-col items-center"
            >
              <p className="font-display text-xl font-semibold tracking-tight text-foreground sm:text-2xl">
                {HERO_CONTENT.statement}
              </p>
              <p className="body-small mt-4 max-w-xl text-foreground-secondary sm:text-base">
                {HERO_CONTENT.supportingText}
              </p>

              <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
                <Link
                  to={HERO_CONTENT.primaryCta.to}
                  className="inline-flex items-center gap-2.5 border border-foreground bg-foreground px-6 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber hover:text-background"
                >
                  {HERO_CONTENT.primaryCta.label}
                  <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </Link>
                <a
                  href={HERO_CONTENT.secondaryCta.href}
                  onClick={handleSecondaryClick}
                  className="inline-flex items-center gap-2 border border-[var(--color-border-strong)] bg-background/80 px-6 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
                >
                  {HERO_CONTENT.secondaryCta.label}
                </a>
              </div>
            </motion.div>
          </div>

          {/* Bottom corner metadata + initial scroll cue */}
          <div className="flex items-end justify-between text-[10px] font-medium uppercase tracking-[0.16em] text-muted">
            <span className="hidden sm:inline">{HERO_CONTENT.cornerMeta.bottomLeft}</span>

            {!portal.isReducedMotion && (
              <motion.span
                style={{ opacity: portal.scrollHintOpacity }}
                className="mx-auto flex items-center gap-2 text-amber sm:mx-0"
              >
                {HERO_CONTENT.cornerMeta.topRight}
                <ChevronDown className="h-3.5 w-3.5" aria-hidden="true" />
              </motion.span>
            )}

            <span className="hidden sm:inline">{HERO_CONTENT.cornerMeta.bottomRight}</span>
          </div>
        </div>
      </div>
    </section>
  );
}
