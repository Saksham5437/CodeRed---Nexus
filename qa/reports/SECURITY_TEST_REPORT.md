# Security Test Report

## 1. Authentication, Authorization & Isolation Results
| Security Check | Observed Result | Status |
| --- | --- | --- |
| Unauthenticated `GET /api/v1/workspaces` | `401 Unauthorized` | PASSED |
| Malformed JWT Bearer token | `401 Unauthorized` | PASSED |
| Standard `user` calling `GET /api/v1/admin/users` | `403 Forbidden` | PASSED |
| User C querying User B Neo4j graph (`/graph/overview`) | `403 Forbidden` | PASSED |
| User C running Impact Analysis on User B workspace | `403 Forbidden` | PASSED |
| User C listing User B ingestion jobs (`/ingestion/jobs`) | `403 Forbidden` | PASSED |
| Client-supplied `"role": "admin"` on public register | `422 Unprocessable Entity` (`extra="forbid"`) | PASSED |
| Rate limiting on `/auth/register` (`5/min`) via Redis | `429 RATE_LIMIT_EXCEEDED` | PASSED |
| Cypher injection / destructive Cypher (`DELETE`, `CREATE`, `DROP`, `;`) | Blocked by `CypherValidator` (`test_ai_pipeline.py`) | PASSED |
| Path traversal filename (`../../evil.py`) & unsupported `.py` upload | Stripped via `PurePath` and rejected (`400 Bad Request`) | PASSED |
| Plaintext passwords / secrets exposure in MySQL or logs | All users stored as `$argon2id$...`; zero secrets in logs or reports | PASSED |
