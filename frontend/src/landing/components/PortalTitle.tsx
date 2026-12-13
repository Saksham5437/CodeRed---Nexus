import { motion, type MotionValue } from 'framer-motion';
import { BRAND_CONFIG } from '@/constants/brand';

interface PortalTitleProps {
  readonly scale: MotionValue<number>;
  readonly letterSpacing: MotionValue<string>;
  readonly leftX: MotionValue<number>;
  readonly rightX: MotionValue<number>;
  readonly isReducedMotion: boolean;
}

/**
 * Split product wordmark centered over the portal seam.
 * Scales up, tightens letter spacing, and splits left/right simultaneously on scroll.
 */
export function PortalTitle({
  scale,
  letterSpacing,
  leftX,
  rightX,
  isReducedMotion,
}: PortalTitleProps) {
  if (isReducedMotion) {
    return (
      <h1
        data-testid="portal-wordmark"
        className="font-display select-none text-center text-5xl font-extrabold tracking-tight text-foreground sm:text-7xl md:text-8xl"
      >
        <span>{BRAND_CONFIG.splitLeft}</span>
        <span>{BRAND_CONFIG.splitRight}</span>
      </h1>
    );
  }

  return (
    <motion.h1
      data-testid="portal-wordmark"
      style={{ scale, letterSpacing }}
      className="font-display flex select-none items-baseline justify-center text-5xl font-extrabold text-foreground will-change-transform sm:text-7xl md:text-8xl"
    >
      <motion.span
        data-testid="portal-wordmark-left"
        style={{ x: leftX }}
        className="inline-block will-change-transform"
      >
        {BRAND_CONFIG.splitLeft}
      </motion.span>
      <motion.span
        data-testid="portal-wordmark-right"
        style={{ x: rightX }}
        className="inline-block will-change-transform"
      >
        {BRAND_CONFIG.splitRight}
      </motion.span>
    </motion.h1>
  );
}
