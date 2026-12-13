# Intelligent Knowledge Graph Visualization — Unisys PS-01

**Code Red 2026 Enterprise Platform**

An intelligent enterprise knowledge graph platform built to explore complex application dependencies, trace upstream and downstream relationships across programs, databases, tables, fields, and business rules, run blast-radius and impact analyses, and generate AI-assisted explanations grounded in real graph relationships.

## Architecture Overview

- **Frontend (`frontend/`)**: React, Vite, TypeScript (strict), Tailwind CSS, Framer Motion, React Router, Zustand, TanStack Query, Shadcn/UI primitives, Lucide React, and Cytoscape.js.
- **Backend (`backend/`)**: Python, FastAPI, Pydantic v2, SQLAlchemy (`PyMySQL`), Alembic, JWT authentication, and modular repository/service/graph/AI layers.
- **Data Stores (`database/`)**:
  - **MySQL 8.x**: Transactional application state, users, sessions, workspaces, notifications, activity history, audit logs, and application configuration (managed via MySQL Workbench or Alembic).
  - **Neo4j**: Enterprise dependency knowledge graph and traversal queries.
  - **Redis**: Caching, rate limiting, and background task infrastructure.
- **Infrastructure (`infrastructure/`)**: Docker, Docker Compose, environment configuration, and CI workflows.

## Quick Start

See [DEVELOPMENT.md](./DEVELOPMENT.md) for MySQL Server setup, MySQL Workbench connection instructions, database creation, Alembic migrations, local development commands, testing, and Docker workflows.

## Engineering Governance

All contributors and AI development sessions must adhere to the standards defined in [AGENTS.md](./AGENTS.md).
