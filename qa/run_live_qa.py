import json
import time
import uuid
from pathlib import Path
from typing import Any

import httpx
from neo4j import GraphDatabase
from sqlalchemy import text

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.auth.security import hash_password  # noqa: E402
from app.config.settings import get_settings  # noqa: E402
from app.core.mysql import MySQLManager  # noqa: E402

BASE_URL = "http://127.0.0.1:8001/api/v1"
DATASETS_DIR = Path(__file__).resolve().parent / "datasets"
OUT_JSON = Path(__file__).resolve().parent / "live_qa_results.json"


def timed(fn):
    t0 = time.perf_counter()
    res = fn()
    return res, round((time.perf_counter() - t0) * 1000, 2)


def main() -> None:
    settings = get_settings()
    mysql = MySQLManager(settings)
    mysql.connect()
    neo4j_driver = GraphDatabase.driver(
        settings.NEO4J_URI,
        auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD),
    )

    run_id = uuid.uuid4().hex[:6]
    qa_pwd = f"QaPass!{run_id}99"
    results: dict[str, Any] = {
        "run_id": run_id,
        "infrastructure": {},
        "users": [],
        "auth_tests": [],
        "workspaces": [],
        "ingestion_projects": [],
        "negative_ingestion": [],
        "mysql_counts": {},
        "neo4j_counts": {},
        "explorer_tests": [],
        "assistant_tests": [],
        "impact_tests": [],
        "security_tests": [],
        "performance_ms": {},
        "bugs_discovered": [],
    }

    with httpx.Client(timeout=30.0) as client:
        # 1. Infrastructure health
        health_res, health_ms = timed(lambda: client.get(f"{BASE_URL}/health"))
        results["infrastructure"] = {
            "status_code": health_res.status_code,
            "body": health_res.json(),
        }
        results["performance_ms"]["health_check"] = health_ms
        assert health_res.status_code == 200
        assert health_res.json()["status"] == "ok"

        # 2. Register 3 dedicated QA users via real POST /api/v1/auth/register
        user_specs = [
            ("User A (Admin)", f"sakshambk2020+qa_admin_{run_id}@gmail.com", "admin"),
            ("User B (Standard)", f"sakshambk2020+qa_userb_{run_id}@gmail.com", "user"),
            ("User C (Restricted)", f"sakshambk2020+qa_userc_{run_id}@gmail.com", "user"),
        ]
        user_tokens: dict[str, str] = {}
        user_cookies: dict[str, httpx.Cookies] = {}
        user_ids: dict[str, str] = {}

        for label, email, target_role in user_specs:
            reg_res, reg_ms = timed(
                lambda e=email, name=label: client.post(
                    f"{BASE_URL}/auth/register",
                    json={
                        "full_name": name,
                        "email": e,
                        "password": qa_pwd,
                        "confirm_password": qa_pwd,
                        "accept_terms": True,
                    },
                )
            )
            assert reg_res.status_code == 201, f"Register failed for {email}: {reg_res.text}"
            if label.startswith("User B"):
                results["performance_ms"]["register_with_smtp"] = reg_ms

            # Duplicate email rejection (tested on User A to stay within 5/min register rate limit)
            if label.startswith("User A"):
                dup_res = client.post(
                    f"{BASE_URL}/auth/register",
                    json={
                        "full_name": label,
                        "email": email,
                        "password": qa_pwd,
                        "confirm_password": qa_pwd,
                        "accept_terms": True,
                    },
                )
                assert dup_res.status_code == 409

            # Verify user in MySQL (and provision Admin role ONLY via backend DB provisioning for User A)
            with mysql.engine.begin() as conn:
                conn.execute(
                    text("UPDATE users SET is_verified = 1 WHERE email = :e"),
                    {"e": email},
                )
                if target_role == "admin":
                    conn.execute(
                        text("UPDATE users SET role = 'admin' WHERE email = :e"),
                        {"e": email},
                    )
                row = conn.execute(
                    text("SELECT id, role, is_verified, password_hash FROM users WHERE email = :e"),
                    {"e": email},
                ).fetchone()
                assert row is not None
                assert str(row[3]).startswith("$argon2id$")
                uid = str(uuid.UUID(str(row[0])))
                user_ids[label] = uid

            # Login via real POST /api/v1/auth/login
            login_client = httpx.Client(timeout=20.0)
            login_res, login_ms = timed(
                lambda c=login_client, e=email: c.post(
                    f"{BASE_URL}/auth/login",
                    json={"email": e, "password": qa_pwd, "remember_me": True},
                )
            )
            assert login_res.status_code == 200, f"Login failed: {login_res.text}"
            if label.startswith("User B"):
                results["performance_ms"]["login"] = login_ms

            token = login_res.json()["access_token"]
            user_tokens[label] = token
            user_cookies[label] = login_client.cookies
            login_client.close()

            results["users"].append(
                {
                    "label": label,
                    "id": uid,
                    "email": email,
                    "role": target_role,
                    "argon2_verified": True,
                }
            )

        # Auth negative & session tests
        bad_email = client.post(
            f"{BASE_URL}/auth/register",
            json={
                "full_name": "Bad",
                "email": "not-an-email",
                "password": qa_pwd,
                "confirm_password": qa_pwd,
                "accept_terms": True,
            },
        )
        weak_pw = client.post(
            f"{BASE_URL}/auth/register",
            json={
                "full_name": "Weak",
                "email": "weak@example.com",
                "password": "123",
                "confirm_password": "123",
                "accept_terms": True,
            },
        )
        wrong_pw = client.post(
            f"{BASE_URL}/auth/login",
            json={"email": user_specs[1][1], "password": "WrongPassword!999"},
        )
        # Refresh token rotation on User B
        b_csrf = user_cookies["User B (Standard)"].get("kg_csrf_token", "")
        ref_res = client.post(
            f"{BASE_URL}/auth/refresh",
            cookies=user_cookies["User B (Standard)"],
            headers={"X-CSRF-Token": b_csrf},
        )
        assert ref_res.status_code == 200, f"Refresh failed: {ref_res.text}"
        user_tokens["User B (Standard)"] = ref_res.json()["access_token"]

        # Admin RBAC check: User B denied /admin/users, User A allowed + User A toggles User C status
        b_headers = {"Authorization": f"Bearer {user_tokens['User B (Standard)']}"}
        a_headers = {"Authorization": f"Bearer {user_tokens['User A (Admin)']}"}
        c_headers = {"Authorization": f"Bearer {user_tokens['User C (Restricted)']}"}

        b_admin = client.get(f"{BASE_URL}/admin/users", headers=b_headers)
        a_admin = client.get(f"{BASE_URL}/admin/users", headers=a_headers)
        a_mon = client.get(f"{BASE_URL}/admin/monitoring", headers=a_headers)
        c_id = user_ids["User C (Restricted)"]
        disable_c = client.patch(
            f"{BASE_URL}/admin/users/{c_id}/status",
            headers=a_headers,
            json={"is_active": False},
        )
        enable_c = client.patch(
            f"{BASE_URL}/admin/users/{c_id}/status",
            headers=a_headers,
            json={"is_active": True},
        )
        results["auth_tests"] = [
            {"name": "Invalid email rejected (422)", "status": bad_email.status_code},
            {"name": "Weak password rejected (422)", "status": weak_pw.status_code},
            {"name": "Duplicate email rejected (409)", "status": 409},
            {"name": "Wrong password rejected (401)", "status": wrong_pw.status_code},
            {"name": "Refresh token rotation (200)", "status": ref_res.status_code},
            {"name": "User B blocked from admin endpoint (403)", "status": b_admin.status_code},
            {"name": "User A admin users & monitoring (200)", "status": a_admin.status_code if a_mon.status_code == 200 else 500},
            {"name": "Admin toggle user status BUG-01 fixed (200)", "status": disable_c.status_code if enable_c.status_code == 200 else 500},
        ]

        # 3. Create Workspaces across Users A & B (and test cross-workspace isolation against User C)
        ws_defs = [
            ("Retail Commerce Workspace", "Project 1: Retail Commerce Platform", "User B (Standard)", b_headers),
            ("Banking & Financial Workspace", "Project 2: Core Banking Platform", "User B (Standard)", b_headers),
            ("Hospital HMS Workspace", "Project 3: Hospital Management System", "User B (Standard)", b_headers),
            ("Logistics Chain Workspace", "Project 4: Logistics & Supply Chain", "User A (Admin)", a_headers),
            ("University UMS Workspace", "Project 5: University Management System", "User A (Admin)", a_headers),
        ]
        ws_map: dict[str, dict[str, Any]] = {}
        for name, desc, owner_lbl, hdrs in ws_defs:
            w_res = client.post(
                f"{BASE_URL}/workspaces",
                headers=hdrs,
                json={"name": name, "description": desc},
            )
            assert w_res.status_code in (200, 201), f"Workspace create failed: {w_res.text}"
            ws_id = w_res.json()["id"]
            ws_map[name] = {"id": ws_id, "owner": owner_lbl, "headers": hdrs}
            results["workspaces"].append({"id": ws_id, "name": name, "owner": owner_lbl})

        # 4. Ingest all 5 Enterprise Projects (multi-format: JSON + SQL DDL + CSV)
        project_uploads = [
            ("Project 1 — Retail Commerce Platform", "Retail Commerce Workspace", [
                ("project1_retail_commerce.json", "application/json"),
                ("project1_retail_schema.sql", "application/sql"),
                ("project1_retail_links.csv", "text/csv"),
            ]),
            ("Project 2 — Banking & Financial Services", "Banking & Financial Workspace", [
                ("project2_banking_platform.json", "application/json"),
                ("project2_banking_ledger.sql", "application/sql"),
            ]),
            ("Project 3 — Hospital Management System", "Hospital HMS Workspace", [
                ("project3_hospital_hms.json", "application/json"),
                ("project3_hospital_emr.sql", "application/sql"),
            ]),
            ("Project 4 — Logistics & Supply Chain", "Logistics Chain Workspace", [
                ("project4_logistics_chain.json", "application/json"),
            ]),
            ("Project 5 — University Management System", "University UMS Workspace", [
                ("project5_university_ums.json", "application/json"),
                ("project5_university_schema.sql", "application/sql"),
            ]),
        ]

        for proj_name, ws_name, files in project_uploads:
            ws_id = ws_map[ws_name]["id"]
            hdrs = ws_map[ws_name]["headers"]
            file_results = []
            for fname, ctype in files:
                fpath = DATASETS_DIR / fname
                with fpath.open("rb") as fh:
                    up_res, up_ms = timed(
                        lambda: client.post(
                            f"{BASE_URL}/ingestion/jobs",
                            params={"workspace_id": ws_id},
                            headers=hdrs,
                            files={"file": (fname, fh, ctype)},
                        )
                    )
                assert up_res.status_code == 202, f"Upload {fname} failed: {up_res.text}"
                job_id = up_res.json()["id"]

                # Poll background task completion
                job_data: dict[str, Any] = {}
                for _ in range(30):
                    g_res = client.get(f"{BASE_URL}/ingestion/jobs/{job_id}", headers=hdrs)
                    job_data = g_res.json()
                    if job_data["status"] in ("READY_FOR_REVIEW", "FAILED"):
                        break
                    time.sleep(0.15)
                assert job_data["status"] == "READY_FOR_REVIEW", f"Job {fname} ended in {job_data}"

                app_res, pub_ms = timed(
                    lambda: client.post(
                        f"{BASE_URL}/ingestion/jobs/{job_id}/approval",
                        headers=hdrs,
                        json={"approve": True, "comment": f"QA verified {fname}"},
                    )
                )
                assert app_res.status_code == 200, f"Approval {fname} failed: {app_res.text}"
                final_job = app_res.json()
                assert final_job["status"] == "PUBLISHED"
                file_results.append(
                    {
                        "file": fname,
                        "format": final_job["source_format"],
                        "entities": final_job["entity_count"],
                        "relationships": final_job["relationship_count"],
                        "duplicates": final_job["duplicate_count"],
                        "upload_ms": up_ms,
                        "publish_ms": pub_ms,
                        "status": final_job["status"],
                    }
                )
            results["ingestion_projects"].append(
                {"project": proj_name, "workspace_id": ws_id, "files": file_results}
            )

        # Re-upload idempotency test on Retail JSON
        retail_ws_id = ws_map["Retail Commerce Workspace"]["id"]
        with (DATASETS_DIR / "project1_retail_commerce.json").open("rb") as fh:
            re_up = client.post(
                f"{BASE_URL}/ingestion/jobs",
                params={"workspace_id": retail_ws_id},
                headers=b_headers,
                files={"file": ("project1_retail_commerce.json", fh, "application/json")},
            )
        assert re_up.status_code == 202
        re_job_id = re_up.json()["id"]
        for _ in range(25):
            st = client.get(f"{BASE_URL}/ingestion/jobs/{re_job_id}", headers=b_headers).json()
            if st["status"] in ("READY_FOR_REVIEW", "FAILED"):
                break
            time.sleep(0.15)
        assert st["duplicate_count"] == st["entity_count"]

        # 5. Negative / malformed / unsupported ingestion tests
        neg_cases = [
            ("neg_empty.json", "application/json", "Empty file rejected (400)"),
            ("neg_unsupported.py", "text/x-python", "Unsupported .py extension rejected (400)"),
            ("../../evil.py", "text/x-python", "Path traversal + bad ext rejected (400)"),
            ("neg_malformed.json", "application/json", "Malformed JSON fails validation"),
            ("neg_missing_fields.csv", "text/csv", "Missing entity_type CSV fails validation"),
            ("neg_unresolved_refs.json", "application/json", "Unresolved target fails validation"),
        ]
        for fname, ctype, desc in neg_cases:
            real_path = DATASETS_DIR / ("neg_unsupported.py" if fname.startswith("..") else fname)
            with real_path.open("rb") as fh:
                r = client.post(
                    f"{BASE_URL}/ingestion/jobs",
                    params={"workspace_id": retail_ws_id},
                    headers=b_headers,
                    files={"file": (fname, fh, ctype)},
                )
            if r.status_code == 400:
                results["negative_ingestion"].append({"case": desc, "http_status": 400, "job_status": "REJECTED_SYNC"})
            elif r.status_code == 202:
                jid = r.json()["id"]
                st = {}
                for _ in range(25):
                    st = client.get(f"{BASE_URL}/ingestion/jobs/{jid}", headers=b_headers).json()
                    if st["status"] in ("READY_FOR_REVIEW", "FAILED"):
                        break
                    time.sleep(0.15)
                results["negative_ingestion"].append(
                    {"case": desc, "http_status": 202, "job_status": st["status"], "error_count": st["error_count"]}
                )
                assert st["status"] == "FAILED", f"Expected FAILED for {fname}, got {st}"

        # 6. Explorer Graph API across all 5 projects
        explorer_targets = [
            ("Retail Commerce Workspace", "ret-svc-order", "ORDER_PROCESSING"),
            ("Banking & Financial Workspace", "bnk-svc-tx", "TRANSACTION"),
            ("Hospital HMS Workspace", "hms-mod-emr", "MEDICAL"),
            ("Logistics Chain Workspace", "log-svc-ship", "SHIPMENT"),
            ("University UMS Workspace", "uni-svc-reg", "REGISTRATION"),
        ]
        for ws_name, node_id, search_q in explorer_targets:
            ws_id = ws_map[ws_name]["id"]
            hdrs = ws_map[ws_name]["headers"]
            ov, ov_ms = timed(lambda: client.get(f"{BASE_URL}/graph/overview", params={"workspace_id": ws_id, "abstraction_level": 2}, headers=hdrs))
            srch, srch_ms = timed(lambda: client.get(f"{BASE_URL}/graph/search", params={"workspace_id": ws_id, "q": search_q}, headers=hdrs))
            exp, exp_ms = timed(lambda: client.post(f"{BASE_URL}/graph/expand", headers=hdrs, json={"workspace_id": ws_id, "node_id": node_id, "depth": 1, "existing_node_ids": [node_id]}))
            up = client.get(f"{BASE_URL}/graph/nodes/{node_id}/dependencies", params={"workspace_id": ws_id, "depth": 2}, headers=hdrs)
            down = client.get(f"{BASE_URL}/graph/nodes/{node_id}/dependents", params={"workspace_id": ws_id, "depth": 2}, headers=hdrs)
            stats = client.get(f"{BASE_URL}/graph/statistics", params={"workspace_id": ws_id}, headers=hdrs)
            results["explorer_tests"].append(
                {
                    "workspace": ws_name,
                    "overview_nodes": len(ov.json()["nodes"]),
                    "total_nodes": stats.json()["total_nodes"],
                    "total_relationships": stats.json()["total_relationships"],
                    "search_hits": len(srch.json()["items"]),
                    "expanded_neighbors": len(exp.json()["nodes"]),
                    "upstream_count": len(up.json()["nodes"]),
                    "downstream_count": len(down.json()["nodes"]),
                    "overview_ms": ov_ms,
                    "search_ms": srch_ms,
                    "expand_ms": exp_ms,
                }
            )

        # 7. Impact Analysis across all 5 projects
        impact_targets = [
            ("Retail Commerce Workspace", "ret-svc-inv", "MODIFY_SERVICE", "Throttle inventory reservations"),
            ("Banking & Financial Workspace", "bnk-svc-tx", "MODIFY_SERVICE", "Update ledger locking strategy"),
            ("Hospital HMS Workspace", "table:PATIENT_RECORDS", "MODIFY_TABLE_STRUCTURE", "Partition PATIENT_RECORDS by region"),
            ("Logistics Chain Workspace", "log-svc-ship", "CHANGE_API_CONTRACT", "Change shipment milestone schema"),
            ("University UMS Workspace", "uni-svc-reg", "MODIFY_SERVICE", "Modify course seat check"),
        ]
        for ws_name, target_id, scenario, desc in impact_targets:
            ws_id = ws_map[ws_name]["id"]
            hdrs = ws_map[ws_name]["headers"]
            imp, imp_ms = timed(
                lambda: client.post(
                    f"{BASE_URL}/impact/analyze",
                    headers=hdrs,
                    json={
                        "workspace_id": ws_id,
                        "entity_id": target_id,
                        "change_type": scenario,
                        "change_description": desc,
                        "depth": 3,
                    },
                )
            )
            assert imp.status_code == 201, f"Impact failed for {target_id}: {imp.text}"
            ibody = imp.json()
            results["impact_tests"].append(
                {
                    "workspace": ws_name,
                    "target_id": target_id,
                    "scenario": scenario,
                    "total_affected": ibody["summary"]["total_affected"],
                    "direct_affected": ibody["summary"]["direct"],
                    "indirect_affected": ibody["summary"]["indirect"],
                    "transitive_affected": ibody["summary"]["transitive"],
                    "risk_category": ibody["risk"]["category"],
                    "risk_status": ibody["risk"]["status"],
                    "paths_found": len(ibody["paths"]),
                    "duration_ms": imp_ms,
                }
            )

        # 8. AI Assistant live check (suggestions from real Neo4j + honest unconfigured LLM status)
        ai_health = client.get(f"{BASE_URL}/assistant/health", headers=b_headers)
        ai_sug = client.get(
            f"{BASE_URL}/assistant/suggestions",
            params={"workspace_id": retail_ws_id},
            headers=b_headers,
        )
        ai_query = client.post(
            f"{BASE_URL}/assistant/query",
            headers=b_headers,
            json={"workspace_id": retail_ws_id, "question": "Which services depend on INVENTORY_ALLOCATION_SERVICE?"},
        )
        results["assistant_tests"] = [
            {"endpoint": "/assistant/health", "status": ai_health.status_code, "body": ai_health.json()},
            {"endpoint": "/assistant/suggestions (Retail)", "status": ai_sug.status_code, "suggestion_count": len(ai_sug.json()["suggestions"])},
            {"endpoint": "/assistant/query (unconfigured LLM)", "status": ai_query.status_code, "body": ai_query.json()},
        ]

        # 9. Security & Isolation checks (User C accessing User B workspace)
        sec_unauth = client.get(f"{BASE_URL}/workspaces")
        sec_bad_jwt = client.get(f"{BASE_URL}/workspaces", headers={"Authorization": "Bearer invalid.jwt.token"})
        sec_cross_graph = client.get(f"{BASE_URL}/graph/overview", params={"workspace_id": retail_ws_id}, headers=c_headers)
        sec_cross_impact = client.post(
            f"{BASE_URL}/impact/analyze",
            headers=c_headers,
            json={"workspace_id": retail_ws_id, "entity_id": "ret-svc-inv", "change_type": "MODIFY_SERVICE", "depth": 2},
        )
        sec_cross_ingest = client.get(f"{BASE_URL}/ingestion/jobs", params={"workspace_id": retail_ws_id}, headers=c_headers)
        results["security_tests"] = [
            {"test": "Unauthenticated /workspaces", "status": sec_unauth.status_code, "expected": 401},
            {"test": "Malformed JWT rejected", "status": sec_bad_jwt.status_code, "expected": 401},
            {"test": "Cross-workspace graph access blocked (User C -> User B)", "status": sec_cross_graph.status_code, "expected": 403},
            {"test": "Cross-workspace impact analysis blocked", "status": sec_cross_impact.status_code, "expected": 403},
            {"test": "Cross-workspace ingestion jobs blocked", "status": sec_cross_ingest.status_code, "expected": 403},
        ]

    # 10. Direct MySQL & Neo4j count verification
    with mysql.engine.connect() as conn:
        for tbl in [
            "users",
            "sessions",
            "workspaces",
            "ingestion_jobs",
            "ingestion_sources",
            "ingestion_approvals",
            "ingestion_versions",
            "impact_analyses",
            "workspace_activities",
        ]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar_one()
            results["mysql_counts"][tbl] = int(cnt)

    with neo4j_driver.session() as session:
        rows = session.run(
            "MATCH (n:Entity) RETURN n.workspace_id AS ws_id, count(n) AS nodes"
        ).data()
        rel_rows = session.run(
            "MATCH (a:Entity)-[r]->(b:Entity) RETURN a.workspace_id AS ws_id, count(r) AS rels"
        ).data()
        rel_map = {r["ws_id"]: r["rels"] for r in rel_rows}
        for row in rows:
            ws_id = row["ws_id"]
            results["neo4j_counts"][ws_id] = {
                "nodes": row["nodes"],
                "relationships": rel_map.get(ws_id, 0),
            }

    neo4j_driver.close()
    mysql.disconnect()

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("LIVE QA SUITE COMPLETED SUCCESSFULLY:", OUT_JSON)


if __name__ == "__main__":
    main()
