import { ROUTES } from '@/app/config/routes';

export interface NavItem {
  readonly label: string;
  readonly href: string;
}

export interface CapabilityCardData {
  readonly id: string;
  readonly index: string;
  readonly title: string;
  readonly description: string;
  readonly tag: string;
  readonly schematic: 'topology' | 'blast-radius' | 'nl-query' | 'lineage';
}

export interface ArchitectureLayer {
  readonly index: string;
  readonly title: string;
  readonly subtitle: string;
  readonly stack: readonly string[];
  readonly detail: string;
}

export const LANDING_NAV_ITEMS: readonly NavItem[] = [
  { label: 'Platform', href: '#platform' },
  { label: 'Capabilities', href: '#capabilities' },
  { label: 'Architecture', href: '#architecture' },
  { label: 'About', href: '#about' },
];

export const HERO_CONTENT = {
  statement: 'Complex systems. Connected intelligence.',
  supportingText:
    'Explore enterprise dependencies, understand hidden relationships and discover the impact of every change through an intelligent knowledge graph.',
  primaryCta: {
    label: 'Explore Platform',
    to: ROUTES.USER.EXPLORER,
  },
  secondaryCta: {
    label: 'See How It Works',
    href: '#graph-intelligence',
  },
  cornerMeta: {
    topLeft: 'KNOWLEDGE TOPOLOGY · V1',
    topRight: 'SCROLL TO ENTER PORTAL',
    bottomLeft: 'PROGRAMS · TABLES · FIELDS · RULES',
    bottomRight: 'ENTERPRISE IMPACT ENGINE',
  },
} as const;

export const STATEMENT_CONTENT = {
  indexNumeral: '02',
  label: 'Enterprise Visibility',
  leadingText: 'Every enterprise system has a story. We make its',
  highlightedPhrase: 'hidden connections',
  trailingText: 'visible.',
  caption:
    'From legacy COBOL and Java modules to relational schemas and governance rules, structural truth lives in the links between artifacts.',
} as const;

export const CAPABILITIES_CONTENT = {
  label: '03 · Platform Capabilities',
  heading: 'Built for architectural clarity at scale.',
  description:
    'Navigate multi-layered dependency graphs, trace downstream blast radii before deployments, and interrogate structural relationships in plain English.',
  primaryAction: {
    label: 'Open Explorer',
    to: ROUTES.USER.EXPLORER,
  },
  secondaryAction: {
    label: 'Inspect Architecture',
    href: '#architecture',
  },
  cards: [
    {
      id: 'knowledge-exploration',
      index: '01',
      title: 'Knowledge Exploration',
      description:
        'Traverse programs, databases, tables, fields, and business rules across multiple abstraction levels.',
      tag: 'Multi-Level Graph',
      schematic: 'topology',
    },
    {
      id: 'impact-intelligence',
      index: '02',
      title: 'Impact Intelligence',
      description:
        'Calculate exact upstream and downstream blast radius before modifying a single schema column or service.',
      tag: 'Blast Radius',
      schematic: 'blast-radius',
    },
    {
      id: 'natural-language-queries',
      index: '03',
      title: 'Natural Language Queries',
      description:
        'Ask operational questions in plain English and receive answers grounded strictly in verified graph paths.',
      tag: 'NL-to-Cypher',
      schematic: 'nl-query',
    },
    {
      id: 'dependency-mapping',
      index: '04',
      title: 'Dependency Mapping',
      description:
        'Surface undocumented cross-system couplings across data stores, batch jobs, and payment workflows.',
      tag: 'Lineage Trace',
      schematic: 'lineage',
    },
  ] satisfies readonly CapabilityCardData[],
} as const;

export const ARCHITECTURE_CONTENT = {
  label: '05 · Technical Foundation',
  heading: 'Layered from raw metadata to visual intelligence.',
  description:
    'A decoupled five-tier architecture separating graph traversal, relational metadata, AI query translation, and interactive visualization.',
  layers: [
    {
      index: '01',
      title: 'DATA SOURCES',
      subtitle: 'Enterprise Systems & Schemas',
      stack: ['COBOL / Java Services', 'Relational DDL', 'Business Rule Catalogs'],
      detail: 'Captures structural definitions from applications, tables, fields, and policy engines.',
    },
    {
      index: '02',
      title: 'INGESTION ENGINE',
      subtitle: 'FastAPI & Relational State',
      stack: ['FastAPI', 'MySQL', 'SQLAlchemy'],
      detail: 'Validates, versions, and persists workspace configurations, audit trails, and ingestion metadata.',
    },
    {
      index: '03',
      title: 'KNOWLEDGE GRAPH',
      subtitle: 'Native Relationship Traversal',
      stack: ['Neo4j', 'Cypher', 'Redis Cache'],
      detail: 'Models programs, databases, tables, fields, and rules as a traversable property graph.',
    },
    {
      index: '04',
      title: 'AI INTELLIGENCE',
      subtitle: 'Grounded Reasoning Layer',
      stack: ['LLM Abstraction', 'NL-to-Cypher', 'Path Citation'],
      detail: 'Translates natural-language questions into parameterized graph queries and cited explanations.',
    },
    {
      index: '05',
      title: 'VISUAL EXPLORATION',
      subtitle: 'Interactive Graph Workspace',
      stack: ['React', 'TypeScript', 'Cytoscape.js'],
      detail: 'Renders multi-abstraction views, upstream/downstream traces, and blast-radius inspections.',
    },
  ] satisfies readonly ArchitectureLayer[],
} as const;

export const FINAL_CTA_CONTENT = {
  label: '06 · Begin Exploration',
  headline: 'Make the invisible connections visible.',
  supportingLine: 'Understand your systems beyond the surface.',
  primaryButton: {
    label: 'Get Started',
    to: ROUTES.PUBLIC.REGISTER,
  },
  secondaryButton: {
    label: 'Explore Platform',
    to: ROUTES.USER.EXPLORER,
  },
  footerStrip: {
    problemStatement: 'Unisys PS-01 · Intelligent Knowledge Graph Visualization',
    eventTag: 'Code Red 2026',
    links: [
      { label: 'Sign In', to: ROUTES.PUBLIC.LOGIN },
      { label: 'Workspace', to: ROUTES.USER.DASHBOARD },
      { label: 'Architecture', href: '#architecture' },
    ],
  },
} as const;
