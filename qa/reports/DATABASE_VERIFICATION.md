# Database Verification Report (MySQL 8.x + Neo4j + Redis)

## 1. Live Infrastructure Connectivity
- **MySQL 8.x (`127.0.0.1:3306 / codered_db`)**: `healthy` (Alembic revision `20261213_0005 (head)`).
- **Neo4j (`bolt://localhost:7687`)**: `healthy`.
- **Redis (`redis://127.0.0.1:6379/0`)**: `healthy`.

## 2. MySQL Table Row Counts (Verified Post-Test)
| Table | Verified Rows |
| --- | --- |
| `users` | 13 |
| `sessions` | 35 |
| `workspaces` | 11 |
| `ingestion_jobs` | 31 |
| `ingestion_sources` | 31 |
| `ingestion_approvals` | 21 |
| `ingestion_versions` | 21 |
| `impact_analyses` | 6 |
| `workspace_activities` | 33 |

## 3. Neo4j Workspace Graph Isolation Counts (Verified via Cypher)
| Workspace | Workspace ID | Nodes (`:Entity`) | Relationships |
| --- | --- | --- | --- |
| Retail Commerce Platform | `84393dcc-0f33-49e7-8a7a-fb77afcc786e` | 26 | 30 |
| Banking & Financial Services | `3406edb0-eaad-48bd-b9fb-0161139a6e93` | 19 | 18 |
| Hospital Management System | `38c2e8e4-42d8-4a97-ba0d-cd7b1a0f4bc4` | 19 | 19 |
| Logistics & Supply Chain | `0aa4aa9c-1c14-41f5-bc34-beb26c6a03bf` | 9 | 8 |
| University Management System | `1fa705b4-0d25-4e55-b67e-e40cc8cb1251` | 18 | 18 |
