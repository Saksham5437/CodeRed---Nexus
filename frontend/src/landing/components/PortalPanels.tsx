import { motion, type MotionValue } from 'framer-motion';

interface PortalPanelsProps {
  readonly leftPanelX: MotionValue<string>;
  readonly rightPanelX: MotionValue<string>;
  readonly seamOpacity: MotionValue<number>;
  readonly isReducedMotion: boolean;
}

/**
 * Two opaque obsidian panels that meet at the center in the closed state
 * and part horizontally as the user scrolls through the Portal Hero.
 */
export function PortalPanels({
  leftPanelX,
  rightPanelX,
  seamOpacity,
  isReducedMotion,
}: PortalPanelsProps) {
  if (isReducedMotion) {
    return null;
  }

  return (
    <div
      aria-hidden="true"
      data-testid="portal-panels"
      className="pointer-events-none absolute inset-0 z-20 flex"
    >
      <motion.div
        data-testid="portal-panel-left"
        style={{ x: leftPanelX }}
        className="h-full w-1/2 border-r border-[var(--color-border)] bg-background will-change-transform"
      />
      <motion.div
        data-testid="portal-panel-right"
        style={{ x: rightPanelX }}
        className="h-full w-1/2 border-l border-[var(--color-border)] bg-background will-change-transform"
      />
      <motion.div
        style={{ opacity: seamOpacity }}
        className="absolute inset-y-0 left-1/2 w-px -translate-x-1/2 bg-[var(--color-border-strong)]"
      />
    </div>
  );
}
