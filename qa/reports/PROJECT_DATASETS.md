# Enterprise Project Datasets & Ingestion Results

Five independent synthetic enterprise projects were generated in `qa/datasets/` and ingested through `POST /api/v1/ingestion/jobs` -> background validation -> `POST /api/v1/ingestion/jobs/{id}/approval` -> Neo4j graph publishing.

| Project | Workspace ID | Uploaded Files & Formats | Entities Published | Relationships Published | Status |
| --- | --- | --- | --- | --- | --- |
| 1. Retail Commerce Platform | `84393dcc-0f33-49e7-8a7a-fb77afcc786e` | `project1_retail_commerce.json` (`json`), `project1_retail_schema.sql` (`sql`), `project1_retail_links.csv` (`csv`) | 26 | 30 | PUBLISHED |
| 2. Banking & Financial Services | `3406edb0-eaad-48bd-b9fb-0161139a6e93` | `project2_banking_platform.json` (`json`), `project2_banking_ledger.sql` (`sql`) | 19 | 18 | PUBLISHED |
| 3. Hospital Management System | `38c2e8e4-42d8-4a97-ba0d-cd7b1a0f4bc4` | `project3_hospital_hms.json` (`json`), `project3_hospital_emr.sql` (`sql`) | 19 | 19 | PUBLISHED |
| 4. Logistics & Supply Chain | `0aa4aa9c-1c14-41f5-bc34-beb26c6a03bf` | `project4_logistics_chain.json` (`json`) | 9 | 8 | PUBLISHED |
| 5. University Management System | `1fa705b4-0d25-4e55-b67e-e40cc8cb1251` | `project5_university_ums.json` (`json`), `project5_university_schema.sql` (`sql`) | 18 | 18 | PUBLISHED |

## Negative / Rejection & Idempotency Tests
- **Empty file (`neg_empty.json`)**: Rejected synchronously (`400 Bad Request`).
- **Unsupported extension (`neg_unsupported.py`)**: Rejected synchronously (`400 Bad Request`).
- **Path traversal filename (`../../evil.py`)**: Stripped safely via `PurePath` and rejected (`400 Bad Request`).
- **Malformed JSON (`neg_malformed.json`)**: Job transitioned to `FAILED` (`validation_failed`), nothing published to Neo4j.
- **Missing CSV `entity_type` (`neg_missing_fields.csv`)**: Job transitioned to `FAILED`, nothing published to Neo4j.
- **Unresolved target reference (`neg_unresolved_refs.json`)**: Caught during validation (`error_count: 1`, `FAILED`), nothing published to Neo4j.
- **Duplicate re-upload (`project1_retail_commerce.json` x2)**: Detected `13/13` existing entity IDs as `duplicate`.
