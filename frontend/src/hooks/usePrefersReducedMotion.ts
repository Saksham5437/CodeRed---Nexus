import { useEffect, useState } from 'react';
import { useReducedMotion } from 'framer-motion';

const QUERY = '(prefers-reduced-motion: reduce)';

/**
 * Evaluates reduced-motion preference reactively from both Framer Motion and media query changes.
 */
export function usePrefersReducedMotion(): boolean {
  const fmReduced = useReducedMotion() ?? false;
  const [mediaReduced, setMediaReduced] = useState<boolean>(() => {
    if (typeof window === 'undefined' || !window.matchMedia) {
      return false;
    }
    return window.matchMedia(QUERY).matches;
  });

  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) {
      return;
    }
    const mql = window.matchMedia(QUERY);
    const update = () => setMediaReduced(mql.matches);
    update();
    mql.addEventListener('change', update);
    return () => mql.removeEventListener('change', update);
  }, []);

  return fmReduced || mediaReduced;
}
