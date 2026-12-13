# Test Users & Authentication Verification

All test accounts were created via real `POST /api/v1/auth/register` API calls against live MySQL (`codered_db`), preserving existing accounts (`sakshambk2020@gmail.com` untouched). No plaintext passwords or tokens are stored in this report.

| Account Label | User ID | Email | Role | Provisioning Method | Auth & RBAC Result |
| --- | --- | --- | --- | --- | --- |
| User A (Admin) | `e34038f6-4610-4b17-b016-b564a532349c` | `sakshambk2020+qa_admin_044e2e@gmail.com` | `admin` | Public register (`user`), then backend DB provisioning to `admin` | PASSED (`200` on `/admin/users`, `/admin/monitoring`, `/admin/users/{id}/status`) |
| User B (Standard) | `d008b0d2-f38b-4358-bb61-b0fcd83b5bd4` | `sakshambk2020+qa_userb_044e2e@gmail.com` | `user` | Public register (`user` default enforced) | PASSED (`200` login, refresh rotation, `403` on `/admin/users`) |
| User C (Restricted) | `314a549b-bd39-4189-b5e6-21775b2a6ee4` | `sakshambk2020+qa_userc_044e2e@gmail.com` | `user` | Public register (`user` default enforced) | PASSED (`403` on User B workspaces/graph/impact/ingestion; Admin status toggle verified) |

## Authentication & Password Storage Checks
- **Password Hashing**: Verified `$argon2id$` prefix in `codered_db.users.password_hash` for all 3 accounts.
- **Duplicate Registration**: `409 Conflict` (`CONFLICT`).
- **Invalid Email**: `422 Unprocessable Entity` (`VALIDATION_ERROR`).
- **Incorrect Password**: `401 Unauthorized`.
- **Refresh Token Rotation**: `200 OK` with CSRF double-submit header validation.
