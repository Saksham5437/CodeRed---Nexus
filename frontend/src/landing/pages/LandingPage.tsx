import { ArchitectureSection } from '@/landing/components/ArchitectureSection';
import { FinalCTA } from '@/landing/components/FinalCTA';
import { KnowledgeGraphPreview } from '@/landing/components/KnowledgeGraphPreview';
import { LandingFooter } from '@/landing/components/LandingFooter';
import { LandingNavbar } from '@/landing/components/LandingNavbar';
import { PortalHero } from '@/landing/components/PortalHero';
import { StatementFold } from '@/landing/components/StatementFold';
import { ThrowableDeck } from '@/landing/components/ThrowableDeck';

/**
 * Complete public-facing landing page composed of six editorial sections.
 * Independent from authenticated application shells while sharing global design tokens.
 */
export function LandingPage() {
  return (
    <div className="min-h-screen overflow-x-clip bg-background text-foreground">
      <LandingNavbar />
      <main>
        <PortalHero />
        <StatementFold />
        <ThrowableDeck />
        <KnowledgeGraphPreview />
        <ArchitectureSection />
        <FinalCTA />
      </main>
      <LandingFooter />
    </div>
  );
}
