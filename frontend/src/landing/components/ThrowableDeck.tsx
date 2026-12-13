import { useCallback, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion';
import { ArrowLeft, ArrowRight } from 'lucide-react';
import { useSectionReveal } from '@/landing/animations/useSectionReveal';
import {
  CAPABILITIES_CONTENT,
  type CapabilityCardData,
} from '@/landing/data/landingContent';

const STACK_ROTATIONS = [0, 2.2, -2.5, 3.4] as const;
const THROW_THRESHOLD_PX = 85;

function CapabilitySchematic({
  variant,
}: {
  readonly variant: CapabilityCardData['schematic'];
}) {
  switch (variant) {
    case 'topology':
      return (
        <svg
          viewBox="0 0 220 72"
          className="h-16 w-full text-foreground-secondary"
          aria-hidden="true"
        >
          <line x1="28" y1="36" x2="96" y2="18" stroke="currentColor" strokeWidth="1" strokeOpacity="0.35" />
          <line x1="28" y1="36" x2="96" y2="54" stroke="currentColor" strokeWidth="1" strokeOpacity="0.35" />
          <line x1="96" y1="18" x2="176" y2="36" stroke="#E8913C" strokeWidth="1" strokeOpacity="0.7" />
          <line x1="96" y1="54" x2="176" y2="36" stroke="#2E6B72" strokeWidth="1" strokeOpacity="0.75" />
          <circle cx="28" cy="36" r="5" fill="#101317" stroke="#EDE7DC" strokeWidth="1.2" />
          <circle cx="96" cy="18" r="5" fill="#101317" stroke="#E8913C" strokeWidth="1.2" />
          <circle cx="96" cy="54" r="5" fill="#101317" stroke="#2E6B72" strokeWidth="1.2" />
          <circle cx="176" cy="36" r="6" fill="#101317" stroke="#EDE7DC" strokeWidth="1.2" />
          <circle cx="176" cy="36" r="2" fill="#E8913C" />
        </svg>
      );
    case 'blast-radius':
      return (
        <svg
          viewBox="0 0 220 72"
          className="h-16 w-full text-foreground-secondary"
          aria-hidden="true"
        >
          <circle cx="110" cy="36" r="30" fill="none" stroke="currentColor" strokeWidth="1" strokeDasharray="3 3" strokeOpacity="0.35" />
          <circle cx="110" cy="36" r="19" fill="none" stroke="#2E6B72" strokeWidth="1" strokeOpacity="0.75" />
          <circle cx="110" cy="36" r="8" fill="none" stroke="#E8913C" strokeWidth="1.2" />
          <circle cx="110" cy="36" r="2.5" fill="#E8913C" />
          <line x1="110" y1="36" x2="140" y2="36" stroke="#E8913C" strokeWidth="1" strokeOpacity="0.65" />
          <circle cx="140" cy="36" r="2.5" fill="#EDE7DC" />
        </svg>
      );
    case 'nl-query':
      return (
        <svg
          viewBox="0 0 220 72"
          className="h-16 w-full text-foreground-secondary"
          aria-hidden="true"
        >
          <rect x="12" y="14" width="124" height="10" fill="none" stroke="currentColor" strokeWidth="1" strokeOpacity="0.35" />
          <line x1="18" y1="19" x2="96" y2="19" stroke="#EDE7DC" strokeWidth="1.2" strokeOpacity="0.75" />
          <line x1="110" y1="30" x2="110" y2="42" stroke="#E8913C" strokeWidth="1" />
          <rect x="44" y="44" width="164" height="14" fill="none" stroke="#2E6B72" strokeWidth="1" strokeOpacity="0.85" />
          <line x1="52" y1="51" x2="148" y2="51" stroke="#E8913C" strokeWidth="1.2" strokeOpacity="0.8" />
          <circle cx="196" cy="51" r="2" fill="#2E6B72" />
        </svg>
      );
    case 'lineage':
      return (
        <svg
          viewBox="0 0 220 72"
          className="h-16 w-full text-foreground-secondary"
          aria-hidden="true"
        >
          {[22, 78, 134, 190].map((x, idx) => (
            <g key={x}>
              {idx < 3 && (
                <line
                  x1={x + 8}
                  y1="36"
                  x2={x + 48}
                  y2="36"
                  stroke={idx === 1 ? '#E8913C' : 'currentColor'}
                  strokeWidth="1"
                  strokeOpacity={idx === 1 ? 0.8 : 0.35}
                />
              )}
              <rect
                x={x - 8}
                y="28"
                width="16"
                height="16"
                fill="#101317"
                stroke={idx === 1 ? '#E8913C' : idx === 2 ? '#2E6B72' : '#EDE7DC'}
                strokeWidth="1"
              />
            </g>
          ))}
        </svg>
      );
  }
}

/**
 * SECTION 03 — PLATFORM CAPABILITIES
 * Two-column editorial block paired with a physical, throwable four-card stack.
 */
export function ThrowableDeck() {
  const prefersReduced = usePrefersReducedMotion();
  const reveal = useSectionReveal(0.05);
  const cards = CAPABILITIES_CONTENT.cards;

  const [order, setOrder] = useState<number[]>(() => cards.map((_, i) => i));
  const [dragX, setDragX] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const [throwDirection, setThrowDirection] = useState<-1 | 0 | 1>(0);

  const dragStartRef = useRef<number | null>(null);
  const activePointerRef = useRef<number | null>(null);

  const cycleNext = useCallback(
    (direction: -1 | 1 = 1) => {
      if (prefersReduced) {
        setOrder((prev) => (prev.length > 1 ? [...prev.slice(1), prev[0]!] : prev));
        return;
      }

      setThrowDirection(direction);
      window.setTimeout(() => {
        setOrder((prev) => (prev.length > 1 ? [...prev.slice(1), prev[0]!] : prev));
        setThrowDirection(0);
        setDragX(0);
      }, 170);
    },
    [prefersReduced],
  );

  const cyclePrev = useCallback(() => {
    setOrder((prev) => {
      if (prev.length <= 1) {
        return prev;
      }
      const last = prev[prev.length - 1]!;
      return [last, ...prev.slice(0, -1)];
    });
    setDragX(0);
    setThrowDirection(0);
  }, []);

  const jumpToCard = useCallback((targetIndex: number) => {
    setOrder((prev) => {
      const pos = prev.indexOf(targetIndex);
      if (pos <= 0) {
        return prev;
      }
      return [...prev.slice(pos), ...prev.slice(0, pos)];
    });
    setDragX(0);
    setThrowDirection(0);
  }, []);

  const handlePointerDown = (event: React.PointerEvent<HTMLDivElement>) => {
    if (throwDirection !== 0) {
      return;
    }
    activePointerRef.current = event.pointerId;
    dragStartRef.current = event.clientX;
    setIsDragging(true);
    event.currentTarget.setPointerCapture(event.pointerId);
  };

  const handlePointerMove = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!isDragging || dragStartRef.current === null || activePointerRef.current !== event.pointerId) {
      return;
    }
    setDragX(event.clientX - dragStartRef.current);
  };

  const finishDrag = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!isDragging || activePointerRef.current !== event.pointerId) {
      return;
    }
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }

    const currentDelta = dragX;
    setIsDragging(false);
    dragStartRef.current = null;
    activePointerRef.current = null;

    if (Math.abs(currentDelta) >= THROW_THRESHOLD_PX) {
      cycleNext(currentDelta > 0 ? 1 : -1);
    } else {
      setDragX(0);
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLDivElement>) => {
    if (event.key === 'ArrowRight') {
      event.preventDefault();
      cycleNext(1);
    } else if (event.key === 'ArrowLeft') {
      event.preventDefault();
      cyclePrev();
    } else if (event.key === 'Home') {
      event.preventDefault();
      setOrder(cards.map((_, i) => i));
    }
  };

  const activeCardIndex = order[0] ?? 0;
  const activeCard = cards[activeCardIndex] ?? cards[0];

  const handleArchitectureScroll = (event: React.MouseEvent<HTMLAnchorElement>) => {
    const target = document.querySelector(CAPABILITIES_CONTENT.secondaryAction.href);
    if (target) {
      event.preventDefault();
      target.scrollIntoView({ behavior: prefersReduced ? 'auto' : 'smooth' });
    }
  };

  return (
    <section
      id="capabilities"
      aria-labelledby="capabilities-heading"
      className="overflow-x-clip border-t border-[var(--color-border)] bg-background py-28 md:py-36"
    >
      <div className="mx-auto grid max-w-[var(--layout-max-width)] grid-cols-1 items-center gap-16 px-6 md:px-10 lg:grid-cols-12 lg:gap-12">
        {/* Left editorial column */}
        <motion.div
          initial={reveal.initial}
          whileInView={reveal.whileInView}
          viewport={reveal.viewport}
          transition={reveal.transition}
          className="lg:col-span-5"
        >
          <p className="label-kicker flex items-center gap-2.5 text-foreground-secondary">
            <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
            {CAPABILITIES_CONTENT.label}
          </p>

          <h2 id="capabilities-heading" className="heading-display-lg mt-5">
            {CAPABILITIES_CONTENT.heading}
          </h2>

          <p className="body-regular mt-6 text-foreground-secondary">
            {CAPABILITIES_CONTENT.description}
          </p>

          <div className="mt-10 flex flex-wrap items-center gap-4">
            <Link
              to={CAPABILITIES_CONTENT.primaryAction.to}
              className="inline-flex items-center gap-2.5 border border-foreground bg-foreground px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-background transition-colors duration-fast hover:border-amber"
            >
              {CAPABILITIES_CONTENT.primaryAction.label}
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>

            <a
              href={CAPABILITIES_CONTENT.secondaryAction.href}
              onClick={handleArchitectureScroll}
              className="inline-flex items-center gap-2 border border-[var(--color-border-strong)] px-5 py-3 font-body text-xs font-semibold uppercase tracking-[0.12em] text-foreground transition-colors duration-fast hover:border-amber hover:text-amber"
            >
              {CAPABILITIES_CONTENT.secondaryAction.label}
            </a>
          </div>
        </motion.div>

        {/* Right throwable card deck */}
        <div className="flex flex-col items-center lg:col-span-7 lg:items-end">
          <div
            role="region"
            aria-roledescription="card deck"
            aria-label="Platform capabilities interactive card deck. Use left or right arrow keys or drag cards to cycle."
            tabIndex={0}
            onKeyDown={handleKeyDown}
            data-testid="throwable-deck"
            className="w-full max-w-[440px] focus:outline-none focus-visible:ring-1 focus-visible:ring-amber"
          >
            <div className="relative h-[370px] w-full select-none sm:h-[400px]">
              {order.map((cardIdx, stackPos) => {
                const card = cards[cardIdx];
                if (!card) {
                  return null;
                }
                const isTop = stackPos === 0;
                const baseRotation = STACK_ROTATIONS[stackPos] ?? 0;
                const offsetX = stackPos * 10;
                const offsetY = stackPos * 10;
                const stackScale = 1 - stackPos * 0.04;

                const computedX = isTop
                  ? throwDirection !== 0
                    ? throwDirection * 360
                    : dragX
                  : offsetX;
                const computedY = isTop ? 0 : offsetY;
                const computedScale = isTop
                  ? isDragging
                    ? 1.03
                    : 1
                  : stackScale;
                const computedRotate = isTop
                  ? throwDirection !== 0
                    ? throwDirection * 14
                    : dragX * 0.065
                  : baseRotation;
                const computedOpacity = isTop && throwDirection !== 0 ? 0 : 1 - stackPos * 0.14;

                return (
                  <motion.div
                    key={card.id}
                    data-testid={`deck-card-${card.index}`}
                    data-stack-pos={stackPos}
                    onPointerDown={isTop ? handlePointerDown : undefined}
                    onPointerMove={isTop ? handlePointerMove : undefined}
                    onPointerUp={isTop ? finishDrag : undefined}
                    onPointerCancel={isTop ? finishDrag : undefined}
                    style={{
                      zIndex: cards.length - stackPos,
                      touchAction: 'pan-y',
                    }}
                    animate={
                      prefersReduced
                        ? {
                            x: offsetX,
                            y: offsetY,
                            scale: stackScale,
                            rotate: 0,
                            opacity: 1 - stackPos * 0.14,
                          }
                        : {
                            x: computedX,
                            y: computedY,
                            scale: computedScale,
                            rotate: computedRotate,
                            opacity: computedOpacity,
                          }
                    }
                    transition={
                      isDragging && isTop
                        ? { duration: 0 }
                        : { type: 'spring', stiffness: 280, damping: 26 }
                    }
                    className={`absolute inset-x-0 top-0 flex h-[340px] flex-col justify-between border border-[var(--color-border-strong)] bg-background-secondary p-7 sm:h-[365px] sm:p-8 ${
                      isTop ? 'cursor-grab active:cursor-grabbing' : 'pointer-events-none'
                    }`}
                  >
                    <div>
                      <div className="flex items-center justify-between border-b border-[var(--color-border)] pb-4">
                        <span className="font-mono text-xs tracking-[0.14em] text-amber">
                          {card.index}
                        </span>
                        <span className="label-kicker text-[10px] text-teal">
                          {card.tag}
                        </span>
                      </div>

                      <h3 className="heading-section mt-6 text-2xl">{card.title}</h3>
                      <p className="body-small mt-3 text-foreground-secondary">
                        {card.description}
                      </p>
                    </div>

                    <div className="border-t border-[var(--color-border)] pt-4">
                      <CapabilitySchematic variant={card.schematic} />
                    </div>
                  </motion.div>
                );
              })}
            </div>

            {/* Deck progress indicators & keyboard-friendly controls */}
            <div className="mt-6 flex items-center justify-between border-t border-[var(--color-border)] pt-4">
              <div className="flex items-center gap-3">
                <span
                  data-testid="deck-counter"
                  className="font-mono text-xs text-foreground-secondary"
                >
                  {activeCard?.index} / 0{cards.length}
                </span>

                <div className="flex items-center gap-1.5" role="tablist" aria-label="Capability cards">
                  {cards.map((card, idx) => {
                    const isActive = idx === activeCardIndex;
                    return (
                      <button
                        key={card.id}
                        type="button"
                        role="tab"
                        aria-selected={isActive}
                        aria-label={`Show card ${card.index}: ${card.title}`}
                        onClick={() => jumpToCard(idx)}
                        className={`h-1.5 transition-all duration-fast ${
                          isActive
                            ? 'w-6 bg-amber'
                            : 'w-2 bg-[var(--color-border-strong)] hover:bg-foreground-secondary'
                        }`}
                      />
                    );
                  })}
                </div>
              </div>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={cyclePrev}
                  aria-label="Previous capability card"
                  data-testid="deck-prev"
                  className="inline-flex h-8 w-8 items-center justify-center border border-[var(--color-border)] text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
                >
                  <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
                <button
                  type="button"
                  onClick={() => cycleNext(1)}
                  aria-label="Next capability card"
                  data-testid="deck-next"
                  className="inline-flex h-8 w-8 items-center justify-center border border-[var(--color-border)] text-foreground-secondary transition-colors duration-fast hover:border-amber hover:text-amber"
                >
                  <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
