# AGENTS.md — Engineering Rules & Architectural Standards

This document establishes the permanent engineering governance for **Intelligent Knowledge Graph Visualization (Unisys PS-01)** for Code Red 2026. Every human contributor and AI engineering session must follow these rules without exception.

---

## Core Engineering Rules

1. **Follow the established project architecture.**
   Respect the monorepo boundaries across `frontend/`, `backend/`, `database/`, `infrastructure/`, and `docs/`. Place new modules strictly within their designated domain layers.
2. **Never create unnecessarily large files.**
   Split large modules, hooks, services, and components into cohesive, single-responsibility files.
3. **Keep components modular and reusable.**
   Build shared primitives under `frontend/src/components/` and feature-specific modules inside their respective domain folders (`landing/`, `auth/`, `user/`, `admin/`).
4. **Use TypeScript strict mode.**
   `strict: true`, `noUnusedLocals`, `noUnusedParameters`, and strict null checking must remain enabled in `frontend/tsconfig.json`.
5. **Avoid unnecessary use of `any`.**
   Define explicit interfaces, discriminated unions, and Zod/TypeScript types in `frontend/src/types/` or domain type files.
6. **Keep API logic separate from UI components.**
   Components must never perform raw `fetch` or `axios` calls directly; consume backend data through service modules and TanStack Query hooks.
7. **Use centralized API services.**
   All HTTP communication must route through the centralized API client in `frontend/src/services/`.
8. **Use environment variables for secrets.**
   Never hardcode database credentials, JWT secrets, or LLM API keys. Always load secrets via environment variables and document keys in `.env.example` files.
9. **Implement proper loading, empty, and error states.**
   Every asynchronous view and data-fetching boundary must handle loading, empty, and error states cleanly without silent failures.
10. **Validate user inputs.**
    Validate inputs both on the frontend and via Pydantic schemas on the backend.
11. **Use consistent naming conventions.**
    - React components & types: `PascalCase`
    - Hooks: `useCamelCase`
    - Utility/service files: `camelCase` or `kebab-case` consistent with folder conventions
    - Python modules, functions, variables: `snake_case`; Python classes/schemas: `PascalCase`
12. **Never duplicate existing components.**
    Check `frontend/src/components/` and `backend/app/` before introducing new utilities, UI primitives, or repositories.
13. **Never break previously working functionality.**
    Verify existing builds, type checks, and test suites pass after every change.
14. **Test changes before considering a phase complete.**
    Run unit, integration, and E2E checks (`pytest`, `vitest`, `tsc`, `playwright` as applicable) before concluding any task.
15. **Keep frontend and backend responsibilities separate.**
    Business rules, graph traversal logic, authorization enforcement, and AI prompt orchestration belong on the backend. Presentation, interaction state, and visualization belong on the frontend.
16. **Write meaningful comments only when necessary.**
    Document non-obvious invariants, architectural rationale, and public module/function contracts; avoid noisy line-by-line narration.
17. **Never use placeholder functionality when a real implementation is expected.**
    Do not fabricate database records, fake database connections, or mock API success responses in production code paths.
18. **Maintain the established visual design system across every page.**
    Strictly preserve the tokens in `frontend/src/styles/tokens.css`:
    - Surfaces: `#0A0C0E` (primary), `#101317` (secondary)
    - Typography: `Syne` (display 600–800), `Sora` (body 400–600), foreground `#EDE7DC`, secondary `#9EA5A8`, muted `#6C7378`
    - Accents: `#E8913C` (amber) and `#2E6B72` (teal) **exclusively** for text, small indicators, dots, and hairline rules—never large solid accent backgrounds.
    - No gradients, glows, heavy shadows, generic glassmorphism, or bento grids.
19. **Prioritize accessibility and responsiveness.**
    Use semantic HTML landmarks, keyboard navigation, sufficient contrast, and responsive layouts across viewports.
20. **Document significant architectural changes.**
    Update `docs/` and `DEVELOPMENT.md` whenever database schemas, API contracts, infrastructure services, or routing boundaries change.

---

## Backend Layering Contract

- `app/api/v1/endpoints/` — HTTP request/response translation only; zero business logic or direct DB queries.
- `app/services/` — Domain orchestration and business rules.
- `app/repositories/` — MySQL data access via SQLAlchemy sessions (`PyMySQL`).
- `app/graph/` — Neo4j Cypher queries, graph adapters, and traversal logic.
- `app/ai/` — LLM provider abstractions, NL-to-graph translation, and explanation services.
- `app/schemas/` — Pydantic v2 request/response DTOs.
- `app/models/` — SQLAlchemy ORM models.
- `app/core/` — Configuration, logging, security, exceptions, and database/cache connection managers.

---

## Git & Remote Workflow

- Primary GitHub remote (`origin`): `https://github.com/Saksham5437/CodeRed---Nexus.git` (branch `main`).
- After verifying changes on each task/phase, commit and push automatically to `origin main`.
- **Never** commit `.env`, `.dev_mailbox.jsonl`, `.venv/`, `node_modules/`, or any real credentials/secrets; always inspect `git status` before staging/pushing.
