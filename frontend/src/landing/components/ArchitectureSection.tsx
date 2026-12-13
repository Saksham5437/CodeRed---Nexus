import { motion } from 'framer-motion';
import { ArrowDown } from 'lucide-react';
import { useSectionReveal } from '@/landing/animations/useSectionReveal';
import { ARCHITECTURE_CONTENT } from '@/landing/data/landingContent';

/**
 * SECTION 05 — TECHNICAL FOUNDATION
 * Five-tier enterprise stack progression from data ingestion to graph-grounded AI and React visualization.
 */
export function ArchitectureSection() {
  const headerReveal = useSectionReveal(0.05);

  return (
    <section
      id="architecture"
      aria-labelledby="architecture-heading"
      className="border-t border-[var(--color-border)] bg-background py-28 md:py-36"
    >
      <div className="mx-auto max-w-[var(--layout-max-width)] px-6 md:px-10">
        <motion.div
          initial={headerReveal.initial}
          whileInView={headerReveal.whileInView}
          viewport={headerReveal.viewport}
          transition={headerReveal.transition}
          className="grid grid-cols-1 gap-8 border-b border-[var(--color-border)] pb-12 lg:grid-cols-12"
        >
          <div className="lg:col-span-7">
            <p className="label-kicker flex items-center gap-2.5 text-foreground-secondary">
              <span className="h-1.5 w-1.5 rounded-full bg-teal" aria-hidden="true" />
              {ARCHITECTURE_CONTENT.label}
            </p>
            <h2 id="architecture-heading" className="heading-display-lg mt-4">
              {ARCHITECTURE_CONTENT.heading}
            </h2>
          </div>

          <div className="flex items-end lg:col-span-5">
            <p className="body-regular text-foreground-secondary">
              {ARCHITECTURE_CONTENT.description}
            </p>
          </div>
        </motion.div>

        <ol className="mt-12 space-y-0">
          {ARCHITECTURE_CONTENT.layers.map((layer, idx) => {
            const isLast = idx === ARCHITECTURE_CONTENT.layers.length - 1;

            return (
              <li key={layer.index} className="relative">
                <div className="grid grid-cols-1 items-start gap-6 border border-[var(--color-border)] bg-background-secondary p-6 transition-colors duration-fast hover:border-[var(--color-border-strong)] md:grid-cols-12 md:p-8">
                  <div className="flex items-center gap-4 md:col-span-4">
                    <span className="font-mono text-xs tracking-[0.14em] text-amber">
                      {layer.index}
                    </span>
                    <div>
                      <h3 className="font-display text-lg font-bold tracking-tight text-foreground">
                        {layer.title}
                      </h3>
                      <p className="body-small text-muted">{layer.subtitle}</p>
                    </div>
                  </div>

                  <p className="body-small text-foreground-secondary md:col-span-5">
                    {layer.detail}
                  </p>

                  <div className="flex flex-wrap gap-2 md:col-span-3 md:justify-end">
                    {layer.stack.map((tech) => (
                      <span
                        key={tech}
                        className="border border-[var(--color-border)] bg-background px-2.5 py-1 font-mono text-[11px] text-foreground-secondary"
                      >
                        {tech}
                      </span>
                    ))}
                  </div>
                </div>

                {!isLast && (
                  <div
                    aria-hidden="true"
                    className="flex h-9 items-center justify-center text-muted"
                  >
                    <ArrowDown className="h-4 w-4 text-teal" />
                  </div>
                )}
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}
