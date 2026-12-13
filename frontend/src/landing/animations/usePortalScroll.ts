import { type RefObject } from 'react';
import {
  type MotionValue,
  useScroll,
  useTransform,
} from 'framer-motion';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';

export interface PortalScrollTransforms {
  readonly isReducedMotion: boolean;
  readonly scrollYProgress: MotionValue<number>;
  readonly leftPanelX: MotionValue<string>;
  readonly rightPanelX: MotionValue<string>;
  readonly seamOpacity: MotionValue<number>;
  readonly backgroundScale: MotionValue<number>;
  readonly duotoneOpacity: MotionValue<number>;
  readonly leftDotX: MotionValue<string>;
  readonly rightDotX: MotionValue<string>;
  readonly dotsOpacity: MotionValue<number>;
  readonly wordmarkScale: MotionValue<number>;
  readonly wordmarkLetterSpacing: MotionValue<string>;
  readonly leftWordmarkX: MotionValue<number>;
  readonly rightWordmarkX: MotionValue<number>;
  readonly contentOpacity: MotionValue<number>;
  readonly contentY: MotionValue<number>;
  readonly scrollHintOpacity: MotionValue<number>;
}

/**
 * Scroll-linked motion mapping for the Section 01 Portal Hero.
 * All input ranges span [0, ..., 1] explicitly so hardware-accelerated timelines hold terminal states.
 */
export function usePortalScroll(
  containerRef: RefObject<HTMLElement | null>,
  isCompactViewport = false,
): PortalScrollTransforms {
  const prefersReduced = usePrefersReducedMotion();

  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ['start start', 'end end'],
  });

  // Panels start closed (0%) and part completely over [0.02, 0.58]
  const leftPanelX = useTransform(scrollYProgress, [0, 0.02, 0.58, 1], ['0%', '0%', '-100%', '-100%']);
  const rightPanelX = useTransform(scrollYProgress, [0, 0.02, 0.58, 1], ['0%', '0%', '100%', '100%']);
  const seamOpacity = useTransform(scrollYProgress, [0, 0.14, 1], [1, 0, 0]);

  // Background photograph transitions from oversized to normal scale
  const startBgScale = isCompactViewport ? 1.06 : 1.16;
  const backgroundScale = useTransform(scrollYProgress, [0, 0.72, 1], [startBgScale, 1, 1]);

  // Amber + teal duotone overlay gradually emerges as the portal opens
  const duotoneOpacity = useTransform(scrollYProgress, [0, 0.04, 0.55, 1], [0.06, 0.06, 0.42, 0.42]);

  // Accent dots travel from center toward opposite edges
  const dotReach = isCompactViewport ? 32 : 40;
  const leftDotX = useTransform(
    scrollYProgress,
    [0, 0.02, 0.58, 1],
    ['0vw', '0vw', `-${dotReach}vw`, `-${dotReach}vw`],
  );
  const rightDotX = useTransform(
    scrollYProgress,
    [0, 0.02, 0.58, 1],
    ['0vw', '0vw', `${dotReach}vw`, `${dotReach}vw`],
  );
  const dotsOpacity = useTransform(scrollYProgress, [0, 0.55, 0.78, 1], [1, 1, 0.25, 0.25]);

  // Split wordmark scales up, tightens tracking, and separates left/right simultaneously
  const startScale = isCompactViewport ? 0.86 : 0.76;
  const endScale = isCompactViewport ? 1.02 : 1.1;
  const wordmarkScale = useTransform(
    scrollYProgress,
    [0, 0.56, 1],
    [startScale, endScale, endScale],
  );
  const startTracking = isCompactViewport ? '0.16em' : '0.26em';
  const wordmarkLetterSpacing = useTransform(
    scrollYProgress,
    [0, 0.56, 1],
    [startTracking, '-0.03em', '-0.03em'],
  );
  const splitOffset = isCompactViewport ? 12 : 28;
  const leftWordmarkX = useTransform(scrollYProgress, [0, 0.56, 1], [0, -splitOffset, -splitOffset]);
  const rightWordmarkX = useTransform(scrollYProgress, [0, 0.56, 1], [0, splitOffset, splitOffset]);

  // Hero supporting copy & CTAs emerge once panels are mostly parted and remain visible
  const contentOpacity = useTransform(scrollYProgress, [0, 0.34, 0.62, 1], [0, 0, 1, 1]);
  const contentY = useTransform(scrollYProgress, [0, 0.34, 0.62, 1], [18, 18, 0, 0]);
  const scrollHintOpacity = useTransform(scrollYProgress, [0, 0.18, 1], [1, 0, 0]);

  return {
    isReducedMotion: prefersReduced,
    scrollYProgress,
    leftPanelX,
    rightPanelX,
    seamOpacity,
    backgroundScale,
    duotoneOpacity,
    leftDotX,
    rightDotX,
    dotsOpacity,
    wordmarkScale,
    wordmarkLetterSpacing,
    leftWordmarkX,
    rightWordmarkX,
    contentOpacity,
    contentY,
    scrollHintOpacity,
  };
}
