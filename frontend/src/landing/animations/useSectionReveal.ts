import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';

export interface SectionRevealProps {
  readonly initial: { opacity: number; y: number };
  readonly whileInView: { opacity: number; y: number };
  readonly viewport: { once: true; amount: number };
  readonly transition: { duration: number; delay: number; ease: [number, number, number, number] };
}

/**
 * Provides one-time section reveal props that honor prefers-reduced-motion.
 */
export function useSectionReveal(delay = 0, distance = 18): SectionRevealProps {
  const prefersReduced = usePrefersReducedMotion();

  if (prefersReduced) {
    return {
      initial: { opacity: 1, y: 0 },
      whileInView: { opacity: 1, y: 0 },
      viewport: { once: true, amount: 0.1 },
      transition: { duration: 0, delay: 0, ease: [0.22, 1, 0.36, 1] },
    };
  }

  return {
    initial: { opacity: 0, y: distance },
    whileInView: { opacity: 1, y: 0 },
    viewport: { once: true, amount: 0.14 },
    transition: { duration: 0.55, delay, ease: [0.22, 1, 0.36, 1] },
  };
}
