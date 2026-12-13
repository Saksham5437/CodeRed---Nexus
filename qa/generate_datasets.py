import csv
import json
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "datasets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_json(name: str, data: object) -> None:
    (OUT_DIR / name).write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_text(name: str, content: str) -> None:
    (OUT_DIR / name).write_text(content, encoding="utf-8")


def build_projects() -> None:
    # 1. Retail Commerce Platform (JSON + SQL DDL + CSV)
    retail_json = {
        "entities": [
            {"id": "ret-app", "entity_type": "APPLICATION", "name": "RETAIL_COMMERCE_PLATFORM", "description": "Omnichannel retail commerce suite", "metadata": {"criticality": "high", "tier": "tier-1"}},
            {"id": "ret-mod-cust", "entity_type": "MODULE", "name": "CUSTOMER_DOMAIN_MODULE", "description": "Customer profile & loyalty module", "metadata": {"criticality": "high"}},
            {"id": "ret-mod-ord", "entity_type": "MODULE", "name": "ORDER_PROCESSING_MODULE", "description": "Order orchestration & checkout", "metadata": {"criticality": "critical"}},
            {"id": "ret-mod-inv", "entity_type": "MODULE", "name": "INVENTORY_MODULE", "description": "SKU stock reservation & warehouse sync", "metadata": {"criticality": "critical"}},
            {"id": "ret-api-checkout", "entity_type": "API", "name": "CHECKOUT_API", "description": "POST /checkout public commerce gateway", "metadata": {"criticality": "critical"}},
            {"id": "ret-svc-order", "entity_type": "SERVICE", "name": "ORDER_PROCESSING_SERVICE", "description": "Validates cart, reserves stock, triggers payment", "metadata": {"criticality": "critical"}},
            {"id": "ret-svc-inv", "entity_type": "SERVICE", "name": "INVENTORY_ALLOCATION_SERVICE", "description": "Real-time inventory availability & reservation", "metadata": {"criticality": "critical"}},
            {"id": "ret-svc-pay", "entity_type": "SERVICE", "name": "RETAIL_PAYMENT_SERVICE", "description": "Captures card & wallet payments", "metadata": {"criticality": "critical"}},
            {"id": "ret-prg-sync", "entity_type": "PROGRAM", "name": "INVENTORY_RECONCILIATION_BATCH", "description": "Nightly SKU stock reconciliation", "metadata": {"criticality": "medium"}},
            {"id": "ret-fn-tax", "entity_type": "FUNCTION", "name": "CALCULATE_ORDER_TAX", "description": "Regional VAT/GST tax calculation", "metadata": {"criticality": "high"}},
            {"id": "ret-rule-stock", "entity_type": "BUSINESS_RULE", "name": "PREVENT_NEGATIVE_INVENTORY_RULE", "description": "Blocks checkout when available stock < requested qty", "metadata": {"criticality": "high"}},
            {"id": "ret-db", "entity_type": "DATABASE", "name": "RETAIL_CORE_DB", "description": "Primary retail OLTP database", "metadata": {"criticality": "critical"}},
            {"id": "ret-rpt-sales", "entity_type": "REPORT", "name": "DAILY_REVENUE_REPORT", "description": "Executive daily gross merchandise value report", "metadata": {"criticality": "medium"}},
        ],
        "relationships": [
            {"id": "ret-r1", "source_id": "ret-app", "target_id": "ret-mod-cust", "relationship_type": "CONTAINS"},
            {"id": "ret-r2", "source_id": "ret-app", "target_id": "ret-mod-ord", "relationship_type": "CONTAINS"},
            {"id": "ret-r3", "source_id": "ret-app", "target_id": "ret-mod-inv", "relationship_type": "CONTAINS"},
            {"id": "ret-r4", "source_id": "ret-api-checkout", "target_id": "ret-svc-order", "relationship_type": "CALLS"},
            {"id": "ret-r5", "source_id": "ret-mod-ord", "target_id": "ret-svc-order", "relationship_type": "CONTAINS"},
            {"id": "ret-r6", "source_id": "ret-mod-inv", "target_id": "ret-svc-inv", "relationship_type": "CONTAINS"},
            {"id": "ret-r7", "source_id": "ret-svc-order", "target_id": "ret-svc-inv", "relationship_type": "CALLS"},
            {"id": "ret-r8", "source_id": "ret-svc-order", "target_id": "ret-svc-pay", "relationship_type": "CALLS"},
            {"id": "ret-r9", "source_id": "ret-svc-order", "target_id": "ret-fn-tax", "relationship_type": "USES"},
            {"id": "ret-r10", "source_id": "ret-svc-inv", "target_id": "ret-rule-stock", "relationship_type": "IMPLEMENTS"},
            {"id": "ret-r11", "source_id": "ret-prg-sync", "target_id": "ret-svc-inv", "relationship_type": "DEPENDS_ON"},
            {"id": "ret-r12", "source_id": "ret-svc-order", "target_id": "ret-db", "relationship_type": "WRITES_TO"},
            {"id": "ret-r13", "source_id": "ret-svc-inv", "target_id": "ret-db", "relationship_type": "READS_FROM"},
            {"id": "ret-r14", "source_id": "ret-rpt-sales", "target_id": "ret-db", "relationship_type": "READS_FROM"},
            {"id": "ret-r15", "source_id": "ret-rpt-sales", "target_id": "ret-svc-pay", "relationship_type": "DEPENDS_ON"},
        ],
    }
    write_json("project1_retail_commerce.json", retail_json)

    retail_sql = """CREATE TABLE RETAIL_CUSTOMERS (
  customer_id VARCHAR(36) PRIMARY KEY,
  email VARCHAR(255) NOT NULL,
  loyalty_tier VARCHAR(32) NOT NULL
);
CREATE TABLE RETAIL_INVENTORY (
  sku_id VARCHAR(36) PRIMARY KEY,
  available_qty INT NOT NULL,
  reserved_qty INT NOT NULL
);
CREATE TABLE RETAIL_ORDERS (
  order_id VARCHAR(36) PRIMARY KEY,
  customer_id VARCHAR(36) NOT NULL,
  sku_id VARCHAR(36) NOT NULL,
  total_amount DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES RETAIL_CUSTOMERS(customer_id),
  FOREIGN KEY (sku_id) REFERENCES RETAIL_INVENTORY(sku_id)
);
"""
    write_text("project1_retail_schema.sql", retail_sql)

    with (OUT_DIR / "project1_retail_links.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "source_id", "target_id", "relationship_type", "entity_type", "name", "description"])
        w.writerow(["", "ret-svc-order", "table:RETAIL_ORDERS", "WRITES_TO", "", "", ""])
        w.writerow(["", "ret-svc-inv", "table:RETAIL_INVENTORY", "READS_FROM", "", "", ""])
        w.writerow(["", "ret-rpt-sales", "table:RETAIL_ORDERS", "READS_FROM", "", "", ""])

    # 2. Banking and Financial Services Platform
    banking_json = {
        "entities": [
            {"id": "bnk-app", "entity_type": "APPLICATION", "name": "CORE_BANKING_PLATFORM", "description": "Enterprise retail & commercial banking suite", "metadata": {"criticality": "critical"}},
            {"id": "bnk-mod-acct", "entity_type": "MODULE", "name": "CUSTOMER_ACCOUNTS_MODULE", "description": "KYC & account lifecycle", "metadata": {"criticality": "high"}},
            {"id": "bnk-mod-tx", "entity_type": "MODULE", "name": "TRANSACTION_PROCESSING_MODULE", "description": "Real-time ledger posting & clearing", "metadata": {"criticality": "critical"}},
            {"id": "bnk-svc-auth", "entity_type": "SERVICE", "name": "BANKING_AUTH_SERVICE", "description": "MFA & PSD2 session security", "metadata": {"criticality": "critical"}},
            {"id": "bnk-svc-tx", "entity_type": "SERVICE", "name": "TRANSACTION_PROCESSING_SERVICE", "description": "Atomic debit/credit engine", "metadata": {"criticality": "critical"}},
            {"id": "bnk-svc-pay", "entity_type": "SERVICE", "name": "WIRE_PAYMENT_SERVICE", "description": "SWIFT / ACH settlement gateway", "metadata": {"criticality": "critical"}},
            {"id": "bnk-svc-fraud", "entity_type": "SERVICE", "name": "FRAUD_DETECTION_SERVICE", "description": "Real-time anomaly & velocity scoring", "metadata": {"criticality": "critical"}},
            {"id": "bnk-svc-loan", "entity_type": "SERVICE", "name": "LOAN_UNDERWRITING_SERVICE", "description": "Credit scoring & loan origination", "metadata": {"criticality": "high"}},
            {"id": "bnk-rule-aml", "entity_type": "BUSINESS_RULE", "name": "AML_COMPLIANCE_RULE", "description": "Flags single transfers > $10,000 for regulatory review", "metadata": {"criticality": "critical"}},
            {"id": "bnk-db", "entity_type": "DATABASE", "name": "LEDGER_CORE_DB", "description": "Double-entry financial ledger DB", "metadata": {"criticality": "critical"}},
            {"id": "bnk-rpt-reg", "entity_type": "REPORT", "name": "REGULATORY_COMPLIANCE_REPORT", "description": "Daily central bank audit submission", "metadata": {"criticality": "high"}},
        ],
        "relationships": [
            {"id": "bnk-r1", "source_id": "bnk-app", "target_id": "bnk-mod-acct", "relationship_type": "CONTAINS"},
            {"id": "bnk-r2", "source_id": "bnk-app", "target_id": "bnk-mod-tx", "relationship_type": "CONTAINS"},
            {"id": "bnk-r3", "source_id": "bnk-svc-tx", "target_id": "bnk-svc-auth", "relationship_type": "DEPENDS_ON"},
            {"id": "bnk-r4", "source_id": "bnk-svc-pay", "target_id": "bnk-svc-tx", "relationship_type": "CALLS"},
            {"id": "bnk-r5", "source_id": "bnk-svc-tx", "target_id": "bnk-svc-fraud", "relationship_type": "TRIGGERS"},
            {"id": "bnk-r6", "source_id": "bnk-svc-fraud", "target_id": "bnk-rule-aml", "relationship_type": "IMPLEMENTS"},
            {"id": "bnk-r7", "source_id": "bnk-svc-loan", "target_id": "bnk-svc-fraud", "relationship_type": "CALLS"},
            {"id": "bnk-r8", "source_id": "bnk-svc-tx", "target_id": "bnk-db", "relationship_type": "WRITES_TO"},
            {"id": "bnk-r9", "source_id": "bnk-svc-loan", "target_id": "bnk-db", "relationship_type": "READS_FROM"},
            {"id": "bnk-r10", "source_id": "bnk-rpt-reg", "target_id": "bnk-db", "relationship_type": "READS_FROM"},
            {"id": "bnk-r11", "source_id": "bnk-rpt-reg", "target_id": "bnk-rule-aml", "relationship_type": "DEPENDS_ON"},
        ],
    }
    write_json("project2_banking_platform.json", banking_json)

    banking_sql = """CREATE TABLE BANK_ACCOUNTS (
  account_id VARCHAR(36) PRIMARY KEY,
  iban VARCHAR(34) NOT NULL,
  balance DECIMAL(16,2) NOT NULL
);
CREATE TABLE BANK_TRANSACTIONS (
  tx_id VARCHAR(36) PRIMARY KEY,
  account_id VARCHAR(36) NOT NULL,
  amount DECIMAL(16,2) NOT NULL,
  FOREIGN KEY (account_id) REFERENCES BANK_ACCOUNTS(account_id)
);
"""
    write_text("project2_banking_ledger.sql", banking_sql)

    # 3. Hospital Management System (fictional schema only)
    hospital_json = {
        "entities": [
            {"id": "hms-app", "entity_type": "APPLICATION", "name": "HOSPITAL_MANAGEMENT_SYSTEM", "description": "Clinical & administrative hospital platform", "metadata": {"criticality": "critical"}},
            {"id": "hms-mod-pat", "entity_type": "MODULE", "name": "PATIENT_MANAGEMENT_MODULE", "description": "Patient registration & demographic index", "metadata": {"criticality": "critical"}},
            {"id": "hms-mod-emr", "entity_type": "MODULE", "name": "ELECTRONIC_MEDICAL_RECORDS", "description": "Clinical notes, diagnoses & vitals", "metadata": {"criticality": "critical"}},
            {"id": "hms-svc-appt", "entity_type": "SERVICE", "name": "APPOINTMENT_SCHEDULER_SERVICE", "description": "Doctor availability & slot booking", "metadata": {"criticality": "high"}},
            {"id": "hms-svc-doc", "entity_type": "SERVICE", "name": "DOCTOR_DIRECTORY_SERVICE", "description": "Physician credentialing & rosters", "metadata": {"criticality": "medium"}},
            {"id": "hms-svc-pharm", "entity_type": "SERVICE", "name": "PHARMACY_DISPENSING_SERVICE", "description": "E-prescription verification & stock", "metadata": {"criticality": "critical"}},
            {"id": "hms-svc-lab", "entity_type": "SERVICE", "name": "LABORATORY_RESULTS_SERVICE", "description": "Diagnostic lab orders & reporting", "metadata": {"criticality": "high"}},
            {"id": "hms-svc-bill", "entity_type": "SERVICE", "name": "HOSPITAL_BILLING_SERVICE", "description": "Inpatient/outpatient charge capture", "metadata": {"criticality": "high"}},
            {"id": "hms-svc-ins", "entity_type": "SERVICE", "name": "INSURANCE_CLAIMS_SERVICE", "description": "Payer eligibility & claim adjudication", "metadata": {"criticality": "high"}},
            {"id": "hms-db", "entity_type": "DATABASE", "name": "CLINICAL_EMR_DB", "description": "Encrypted clinical records store", "metadata": {"criticality": "critical"}},
            {"id": "hms-rule-hipaa", "entity_type": "BUSINESS_RULE", "name": "CLINICAL_ACCESS_AUDIT_RULE", "description": "Requires physician-patient relationship check for EMR reads", "metadata": {"criticality": "critical"}},
        ],
        "relationships": [
            {"id": "hms-r1", "source_id": "hms-app", "target_id": "hms-mod-pat", "relationship_type": "CONTAINS"},
            {"id": "hms-r2", "source_id": "hms-app", "target_id": "hms-mod-emr", "relationship_type": "CONTAINS"},
            {"id": "hms-r3", "source_id": "hms-svc-appt", "target_id": "hms-mod-pat", "relationship_type": "DEPENDS_ON"},
            {"id": "hms-r4", "source_id": "hms-svc-appt", "target_id": "hms-svc-doc", "relationship_type": "CALLS"},
            {"id": "hms-r5", "source_id": "hms-mod-emr", "target_id": "hms-mod-pat", "relationship_type": "DEPENDS_ON"},
            {"id": "hms-r6", "source_id": "hms-svc-pharm", "target_id": "hms-mod-emr", "relationship_type": "READS_FROM"},
            {"id": "hms-r7", "source_id": "hms-svc-lab", "target_id": "hms-mod-emr", "relationship_type": "WRITES_TO"},
            {"id": "hms-r8", "source_id": "hms-svc-bill", "target_id": "hms-svc-pharm", "relationship_type": "DEPENDS_ON"},
            {"id": "hms-r9", "source_id": "hms-svc-bill", "target_id": "hms-svc-lab", "relationship_type": "DEPENDS_ON"},
            {"id": "hms-r10", "source_id": "hms-svc-ins", "target_id": "hms-svc-bill", "relationship_type": "CALLS"},
            {"id": "hms-r11", "source_id": "hms-mod-emr", "target_id": "hms-db", "relationship_type": "WRITES_TO"},
            {"id": "hms-r12", "source_id": "hms-mod-emr", "target_id": "hms-rule-hipaa", "relationship_type": "IMPLEMENTS"},
        ],
    }
    write_json("project3_hospital_hms.json", hospital_json)

    hospital_sql = """CREATE TABLE PATIENT_RECORDS (
  patient_id VARCHAR(36) PRIMARY KEY,
  mrn_number VARCHAR(32) NOT NULL,
  insurance_policy_no VARCHAR(64)
);
CREATE TABLE CLINICAL_ENCOUNTERS (
  encounter_id VARCHAR(36) PRIMARY KEY,
  patient_id VARCHAR(36) NOT NULL,
  attending_physician_id VARCHAR(36) NOT NULL,
  FOREIGN KEY (patient_id) REFERENCES PATIENT_RECORDS(patient_id)
);
"""
    write_text("project3_hospital_emr.sql", hospital_sql)

    # 4. Logistics and Supply Chain Platform
    logistics_json = {
        "entities": [
            {"id": "log-app", "entity_type": "APPLICATION", "name": "LOGISTICS_SUPPLY_CHAIN_PLATFORM", "description": "Global freight & fulfillment orchestration", "metadata": {"criticality": "high"}},
            {"id": "log-mod-wh", "entity_type": "MODULE", "name": "WAREHOUSE_MANAGEMENT_MODULE", "description": "Bin slotting, pick/pack & dock dispatch", "metadata": {"criticality": "high"}},
            {"id": "log-svc-ship", "entity_type": "SERVICE", "name": "SHIPMENT_TRACKING_SERVICE", "description": "Real-time GPS & carrier milestone events", "metadata": {"criticality": "critical"}},
            {"id": "log-svc-fleet", "entity_type": "SERVICE", "name": "FLEET_MANAGEMENT_SERVICE", "description": "Vehicle telemetry & driver dispatch", "metadata": {"criticality": "high"}},
            {"id": "log-svc-route", "entity_type": "SERVICE", "name": "ROUTE_OPTIMIZATION_ENGINE", "description": "Dynamic ETA & multi-stop routing", "metadata": {"criticality": "high"}},
            {"id": "log-svc-deliv", "entity_type": "SERVICE", "name": "LAST_MILE_DELIVERY_SERVICE", "description": "Proof-of-delivery & customer SMS alerts", "metadata": {"criticality": "high"}},
            {"id": "log-svc-invsync", "entity_type": "SERVICE", "name": "INVENTORY_SYNC_SERVICE", "description": "Cross-warehouse stock replication", "metadata": {"criticality": "high"}},
            {"id": "log-svc-vendor", "entity_type": "SERVICE", "name": "VENDOR_PORTAL_SERVICE", "description": "Supplier ASN & PO fulfillment", "metadata": {"criticality": "medium"}},
            {"id": "log-db", "entity_type": "DATABASE", "name": "LOGISTICS_TELEMETRY_DB", "description": "Shipment & fleet telemetry store", "metadata": {"criticality": "high"}},
        ],
        "relationships": [
            {"id": "log-r1", "source_id": "log-app", "target_id": "log-mod-wh", "relationship_type": "CONTAINS"},
            {"id": "log-r2", "source_id": "log-svc-deliv", "target_id": "log-svc-ship", "relationship_type": "DEPENDS_ON"},
            {"id": "log-r3", "source_id": "log-svc-route", "target_id": "log-svc-fleet", "relationship_type": "DEPENDS_ON"},
            {"id": "log-r4", "source_id": "log-svc-ship", "target_id": "log-svc-route", "relationship_type": "CALLS"},
            {"id": "log-r5", "source_id": "log-mod-wh", "target_id": "log-svc-invsync", "relationship_type": "TRIGGERS"},
            {"id": "log-r6", "source_id": "log-svc-vendor", "target_id": "log-svc-invsync", "relationship_type": "CALLS"},
            {"id": "log-r7", "source_id": "log-svc-ship", "target_id": "log-db", "relationship_type": "WRITES_TO"},
            {"id": "log-r8", "source_id": "log-svc-deliv", "target_id": "log-db", "relationship_type": "READS_FROM"},
        ],
    }
    write_json("project4_logistics_chain.json", logistics_json)

    # 5. University Management System
    university_json = {
        "entities": [
            {"id": "uni-app", "entity_type": "APPLICATION", "name": "UNIVERSITY_MANAGEMENT_SYSTEM", "description": "Academic & campus administration platform", "metadata": {"criticality": "high"}},
            {"id": "uni-mod-stu", "entity_type": "MODULE", "name": "STUDENT_MANAGEMENT_MODULE", "description": "Admissions, enrollment & student profiles", "metadata": {"criticality": "high"}},
            {"id": "uni-mod-fac", "entity_type": "MODULE", "name": "FACULTY_MANAGEMENT_MODULE", "description": "Faculty workload & department assignments", "metadata": {"criticality": "medium"}},
            {"id": "uni-svc-reg", "entity_type": "SERVICE", "name": "COURSE_REGISTRATION_SERVICE", "description": "Prerequisite validation & seat allocation", "metadata": {"criticality": "critical"}},
            {"id": "uni-svc-att", "entity_type": "SERVICE", "name": "ATTENDANCE_TRACKING_SERVICE", "description": "Lecture attendance & minimum threshold checks", "metadata": {"criticality": "medium"}},
            {"id": "uni-svc-exam", "entity_type": "SERVICE", "name": "EXAMINATION_SCHEDULER_SERVICE", "description": "Hall tickets & exam timetables", "metadata": {"criticality": "high"}},
            {"id": "uni-svc-res", "entity_type": "SERVICE", "name": "RESULTS_GRADING_SERVICE", "description": "GPA computation & transcript publishing", "metadata": {"criticality": "critical"}},
            {"id": "uni-svc-fee", "entity_type": "SERVICE", "name": "TUITION_FEE_SERVICE", "description": "Semester invoicing & scholarship ledger", "metadata": {"criticality": "high"}},
            {"id": "uni-svc-lib", "entity_type": "SERVICE", "name": "LIBRARY_MANAGEMENT_SERVICE", "description": "Catalog circulation & clearance holds", "metadata": {"criticality": "low"}},
            {"id": "uni-db", "entity_type": "DATABASE", "name": "ACADEMIC_RECORDS_DB", "description": "Central student & transcript database", "metadata": {"criticality": "critical"}},
        ],
        "relationships": [
            {"id": "uni-r1", "source_id": "uni-app", "target_id": "uni-mod-stu", "relationship_type": "CONTAINS"},
            {"id": "uni-r2", "source_id": "uni-app", "target_id": "uni-mod-fac", "relationship_type": "CONTAINS"},
            {"id": "uni-r3", "source_id": "uni-svc-reg", "target_id": "uni-mod-stu", "relationship_type": "DEPENDS_ON"},
            {"id": "uni-r4", "source_id": "uni-svc-reg", "target_id": "uni-mod-fac", "relationship_type": "READS_FROM"},
            {"id": "uni-r5", "source_id": "uni-svc-att", "target_id": "uni-svc-reg", "relationship_type": "DEPENDS_ON"},
            {"id": "uni-r6", "source_id": "uni-svc-exam", "target_id": "uni-svc-reg", "relationship_type": "DEPENDS_ON"},
            {"id": "uni-r7", "source_id": "uni-svc-exam", "target_id": "uni-svc-att", "relationship_type": "READS_FROM"},
            {"id": "uni-r8", "source_id": "uni-svc-res", "target_id": "uni-svc-exam", "relationship_type": "DEPENDS_ON"},
            {"id": "uni-r9", "source_id": "uni-svc-fee", "target_id": "uni-svc-reg", "relationship_type": "TRIGGERS"},
            {"id": "uni-r10", "source_id": "uni-svc-lib", "target_id": "uni-mod-stu", "relationship_type": "DEPENDS_ON"},
            {"id": "uni-r11", "source_id": "uni-svc-res", "target_id": "uni-db", "relationship_type": "WRITES_TO"},
        ],
    }
    write_json("project5_university_ums.json", university_json)

    uni_sql = """CREATE TABLE STUDENTS (
  student_id VARCHAR(36) PRIMARY KEY,
  roll_number VARCHAR(32) NOT NULL,
  program_code VARCHAR(16) NOT NULL
);
CREATE TABLE COURSE_ENROLLMENTS (
  enrollment_id VARCHAR(36) PRIMARY KEY,
  student_id VARCHAR(36) NOT NULL,
  course_code VARCHAR(16) NOT NULL,
  FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id)
);
"""
    write_text("project5_university_schema.sql", uni_sql)

    # Negative / malformed / unsupported test fixtures
    write_text("neg_empty.json", "")
    write_text("neg_malformed.json", '{"entities": [ {broken json')
    write_text("neg_missing_fields.csv", "id,name,description\nmissing-type-1,Broken Entity,No entity_type column\n")
    write_json(
        "neg_unresolved_refs.json",
        {
            "entities": [{"id": "orphan-svc", "entity_type": "SERVICE", "name": "ORPHAN_SERVICE"}],
            "relationships": [
                {"id": "bad-rel", "source_id": "orphan-svc", "target_id": "MISSING_TARGET", "relationship_type": "CALLS"}
            ],
        },
    )
    write_json(
        "neg_duplicates.json",
        {
            "entities": [
                {"id": "dup-1", "entity_type": "SERVICE", "name": "DUP_SVC"},
                {"id": "dup-1", "entity_type": "SERVICE", "name": "DUP_SVC"},
            ],
            "relationships": [],
        },
    )
    write_text("neg_unsupported.py", "print('should never be executed or accepted')\n")
    print(f"Generated datasets in {OUT_DIR}")


if __name__ == "__main__":
    build_projects()
