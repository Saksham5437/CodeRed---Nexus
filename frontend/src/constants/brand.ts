/**
 * Configurable product brand identity.
 * Update here to rebrand the public landing page and wordmark across all sections.
 */
export interface BrandIdentity {
  readonly wordmark: string;
  readonly splitLeft: string;
  readonly splitRight: string;
  readonly editionLabel: string;
  readonly copyrightOwner: string;
}

export const BRAND_CONFIG: BrandIdentity = {
  wordmark: 'NEXUS.',
  splitLeft: 'NEX',
  splitRight: 'US.',
  editionLabel: 'UNISYS PS-01 · CODE RED 2026',
  copyrightOwner: 'Nexus Knowledge Graph Platform',
};
