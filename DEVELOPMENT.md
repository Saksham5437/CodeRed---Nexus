# DEVELOPMENT.md — Developer Setup & Maintenance Guide

## Prerequisites

- **Node.js**: v20+ (tested with v24.x) and npm
- **Python**: 3.12+ (tested with 3.14.x)
- **MySQL Server 8.x** & **MySQL Workbench** (or Docker Engine 24+ / Compose v2+)

---

## 1. Environment Configuration

Copy the example environment files before running services locally:

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
cp backend/.env.example backend/.env
```

Fill in actual credentials in `.env` and `backend/.env`. Never commit `.env` files.

Required backend MySQL variables (using `mysql+pymysql://USER:PASSWORD@HOST:3306/DATABASE_NAME`):
- `MYSQL_HOST` — MySQL host (`127.0.0.1` for local MySQL Server, or `mysql` inside Docker Compose)
- `MYSQL_PORT` — MySQL port (defaults to `3306`)
- `MYSQL_USER` — MySQL application username
- `MYSQL_PASSWORD` — MySQL password
- `MYSQL_DATABASE` — Target schema name (e.g., `knowledge_graph`)

Other required backend variables:
- `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` — Neo4j Bolt connection
- `REDIS_URL` — Redis URI (`redis://localhost:6379/0`)
- `JWT_SECRET_KEY` — Cryptographic signing secret for JWT tokens
- `LLM_API_KEY` — API key for the configured LLM provider
- `FRONTEND_URL` — Allowed frontend origin(s) for CORS
- `BACKEND_URL` — Public backend base URL
- `EMAIL_PROVIDER` — `unconfigured` (default), `smtp`, or `dev_mailbox` (dev/test only)

### Inspecting Verification & Reset Emails in Development

When `EMAIL_PROVIDER=dev_mailbox` and `ENVIRONMENT=development` in `backend/.env`, verification and password-reset emails are appended locally to `backend/.dev_mailbox.jsonl` without exposing tokens in API responses. Never use `dev_mailbox` in staging or production.

---

## 2. MySQL 8.x & MySQL Workbench Setup

### Start MySQL Server (Windows)

Verify or start the local `MySQL80` Windows service from PowerShell (Administrator) or `services.msc`:

```powershell
Get-Service MySQL80
Start-Service MySQL80
```

> **Important:** Do not run both your local `MySQL80` service and the Docker `mysql` container on port `3306` simultaneously. Use **one** MySQL instance at a time.

### Connect Using MySQL Workbench & Create Database

1. Open **MySQL Workbench** and connect to your local MySQL 8.0 instance (`127.0.0.1:3306`).
2. Open a new SQL tab and create the application database and dedicated user (replace the password):

```sql
CREATE DATABASE IF NOT EXISTS knowledge_graph
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'kg_user'@'localhost' IDENTIFIED BY 'change_me_mysql_password';
CREATE USER IF NOT EXISTS 'kg_user'@'127.0.0.1' IDENTIFIED BY 'change_me_mysql_password';

GRANT ALL PRIVILEGES ON knowledge_graph.* TO 'kg_user'@'localhost';
GRANT ALL PRIVILEGES ON knowledge_graph.* TO 'kg_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

3. Update `backend/.env` with `MYSQL_HOST=127.0.0.1`, `MYSQL_PORT=3306`, `MYSQL_USER=kg_user`, `MYSQL_PASSWORD=...`, and `MYSQL_DATABASE=knowledge_graph`.

---

## 3. Database Migrations (Alembic)

From `backend/` with the virtual environment active and MySQL variables configured in `backend/.env`:

```bash
# Apply all MySQL migrations
alembic upgrade head

# Generate a new migration after model changes
alembic revision --autogenerate -m "describe_change"

# Rollback one revision
alembic downgrade -1
```

### Inspect Application Tables in MySQL Workbench

In MySQL Workbench, refresh the **Schemas** navigator, expand `knowledge_graph` → **Tables**, or execute:

```sql
USE knowledge_graph;
SHOW TABLES;
DESCRIBE users;
DESCRIBE workspaces;
```

Expected application tables after running `alembic upgrade head`:
- `users`, `sessions`, `email_verifications`, `password_resets`
- `workspaces`, `workspace_activities`, `user_notifications`, `user_preferences`
- `alembic_version`

---

## 4. Running Locally

### Backend Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Interactive OpenAPI documentation & health check:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health endpoint: `http://localhost:8000/api/v1/health`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The Vite development server runs at `http://localhost:5173`.

---

## 5. Running with Docker Compose

Validate configuration:
```bash
docker compose config
```

- **Full containerized stack (stop local `MySQL80` first so port `3306` does not conflict):**
  ```bash
  docker compose up --build
  ```
- **Using local MySQL 8.0 Server + containerized Neo4j & Redis only:**
  Keep `MySQL80` running locally, start only Neo4j and Redis in Docker (`docker compose up -d neo4j redis`), set `MYSQL_HOST=127.0.0.1` in `backend/.env` (or `MYSQL_HOST=host.docker.internal` if running backend inside Docker), and start the backend locally.

---

## 6. Testing & Verification

### Frontend
```bash
cd frontend
npm run typecheck     # Strict TypeScript check
npm run lint          # ESLint checks
npm run test          # Vitest unit tests
npm run test:e2e      # Playwright E2E checks
npm run build         # Production Vite bundle
```

### Backend
```bash
cd backend
pytest                # Run unit & integration suites
```
## Phase 07: Advanced Impact Analysis

Impact analysis is available at `/app/impact-analysis` and under `/api/v1/impact`. It performs bounded, read-only Neo4j traversal using relationship semantics from the graph engine, classifies affected entities by path depth, and persists structured analysis history in MySQL. Run the `20261213_0004` Alembic migration before using persistence endpoints.

## Phase 08: Enterprise Data Ingestion

Enterprise ingestion is available at `/app/ingestion` and under `/api/v1/ingestion`. Supported sources are CSV, JSON, and SQL DDL. All sources are staged and validated in MySQL, require explicit approval, and publish through workspace-scoped Neo4j upserts. Run migration `20261213_0005` before enabling the feature.
