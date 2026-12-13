// Deterministic, Idempotent Enterprise Knowledge Graph Demonstration Dataset
// Expected parameter: $workspace_id (string UUID of an explicitly demo-seeded workspace)
// Note: Every node and relationship is explicitly tagged with is_demo = true.

WITH $workspace_id AS ws_id
UNWIND [
  {id: 'app-cust-mgmt', name: 'CUSTOMER MANAGEMENT APPLICATION', entity_type: 'APPLICATION', level: 1, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: null, db: null, desc: 'Core enterprise customer onboarding, order orchestration, and billing application.', source: 'demo://enterprise-catalog/apps/customer-mgmt'},
  {id: 'mod-customer', name: 'CUSTOMER MODULE', entity_type: 'MODULE', level: 2, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: null, desc: 'Domain module governing customer profile lifecycle and validation.', source: 'demo://enterprise-catalog/modules/customer'},
  {id: 'mod-order', name: 'ORDER MODULE', entity_type: 'MODULE', level: 2, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: null, desc: 'Domain module orchestrating customer orders and downstream settlement.', source: 'demo://enterprise-catalog/modules/order'},
  {id: 'svc-customer', name: 'CUSTOMER_SERVICE', entity_type: 'SERVICE', level: 3, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: null, desc: 'Spring/REST service managing customer master profiles.', source: 'demo://src/services/CustomerService.java'},
  {id: 'prg-cust-val', name: 'CUSTOMER_VALIDATION', entity_type: 'PROGRAM', level: 3, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: null, desc: 'Validation program enforcing KYC and tax identifier compliance.', source: 'demo://src/programs/CustomerValidation.cbl'},
  {id: 'svc-order', name: 'ORDER_SERVICE', entity_type: 'SERVICE', level: 3, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: null, desc: 'Order processing service coordinating inventory checks and payments.', source: 'demo://src/services/OrderService.java'},
  {id: 'prg-payment', name: 'PAYMENT_MODULE', entity_type: 'PROGRAM', level: 3, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: null, desc: 'Batch/online settlement processor handling payment authorization.', source: 'demo://src/programs/PaymentModule.cbl'},
  {id: 'api-cust-v2', name: 'CUSTOMER_API_V2', entity_type: 'API', level: 4, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: null, desc: 'Public REST API exposing verified customer profile endpoints.', source: 'demo://openapi/customer-v2.yaml'},
  {id: 'fn-credit-eval', name: 'EVALUATE_CREDIT_LIMIT', entity_type: 'FUNCTION', level: 4, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: null, desc: 'Pure scoring function evaluating customer credit ceiling before order commit.', source: 'demo://src/functions/evaluateCreditLimit.ts'},
  {id: 'rule-credit-04', name: 'CREDIT_RULE_04', entity_type: 'BUSINESS_RULE', level: 4, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: null, desc: 'Policy rule blocking orders exceeding tier credit limit without approval.', source: 'demo://rules/CREDIT_RULE_04.drl'},
  {id: 'db-enterprise', name: 'ENTERPRISE_CORE_DB', entity_type: 'DATABASE', level: 1, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: null, db: 'ENTERPRISE_CORE_DB', desc: 'Canonical relational database backing customer and order ledgers.', source: 'demo://ddl/enterprise_core_db.sql'},
  {id: 'tbl-customer', name: 'CUSTOMER_TABLE', entity_type: 'TABLE', level: 5, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: 'ENTERPRISE_CORE_DB', desc: 'Relational master table storing customer accounts and tiers.', source: 'demo://ddl/tables/customer_table.sql'},
  {id: 'tbl-order', name: 'ORDER_TABLE', entity_type: 'TABLE', level: 5, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: 'ENTERPRISE_CORE_DB', desc: 'Transactional table recording customer order headers and settlement states.', source: 'demo://ddl/tables/order_table.sql'},
  {id: 'fld-cust-id', name: 'CUSTOMER_ID', entity_type: 'FIELD', level: 5, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: 'ENTERPRISE_CORE_DB', desc: 'Primary key column linking customer master records to orders.', source: 'demo://ddl/fields/customer_id.sql'},
  {id: 'fld-cust-tier', name: 'CUSTOMER_TIER', entity_type: 'FIELD', level: 5, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'CUSTOMER MODULE', db: 'ENTERPRISE_CORE_DB', desc: 'Classification field governing SLA priority and credit thresholds.', source: 'demo://ddl/fields/customer_tier.sql'},
  {id: 'rpt-settlement', name: 'SETTLEMENT_REPORT', entity_type: 'REPORT', level: 4, app: 'CUSTOMER MANAGEMENT APPLICATION', mod: 'ORDER MODULE', db: 'ENTERPRISE_CORE_DB', desc: 'Executive daily reconciliation report aggregating settled orders.', source: 'demo://reports/settlement_daily.jrxml'}
] AS node
MERGE (e:Entity {uid: ws_id + ':' + node.id})
SET e.id = node.id,
    e.workspace_id = ws_id,
    e.name = node.name,
    e.entity_type = node.entity_type,
    e.abstraction_level = node.level,
    e.application = node.app,
    e.module = node.mod,
    e.database_name = node.db,
    e.description = node.desc,
    e.source = node.source,
    e.is_demo = true,
    e.created_at = coalesce(e.created_at, datetime());

WITH $workspace_id AS ws_id
UNWIND [
  {id: 'rel-1', src: 'app-cust-mgmt', dst: 'mod-customer', rel_type: 'CONTAINS', desc: 'Customer Management Application contains Customer Module.'},
  {id: 'rel-2', src: 'app-cust-mgmt', dst: 'mod-order', rel_type: 'CONTAINS', desc: 'Customer Management Application contains Order Module.'},
  {id: 'rel-3', src: 'mod-customer', dst: 'svc-customer', rel_type: 'CONTAINS', desc: 'Customer Module owns Customer Service.'},
  {id: 'rel-4', src: 'mod-customer', dst: 'prg-cust-val', rel_type: 'CONTAINS', desc: 'Customer Module owns Customer Validation program.'},
  {id: 'rel-5', src: 'mod-order', dst: 'svc-order', rel_type: 'CONTAINS', desc: 'Order Module owns Order Service.'},
  {id: 'rel-6', src: 'mod-order', dst: 'prg-payment', rel_type: 'CONTAINS', desc: 'Order Module owns Payment Module.'},
  {id: 'rel-7', src: 'svc-customer', dst: 'api-cust-v2', rel_type: 'EXPOSES', desc: 'Customer Service exposes Customer API v2.'},
  {id: 'rel-8', src: 'svc-customer', dst: 'prg-cust-val', rel_type: 'CALLS', desc: 'Customer Service invokes Customer Validation during onboarding.'},
  {id: 'rel-9', src: 'svc-customer', dst: 'tbl-customer', rel_type: 'WRITES_TO', desc: 'Customer Service persists verified customer records to CUSTOMER_TABLE.'},
  {id: 'rel-10', src: 'svc-order', dst: 'tbl-customer', rel_type: 'READS_FROM', desc: 'Order Service reads customer master details from CUSTOMER_TABLE.'},
  {id: 'rel-11', src: 'svc-order', dst: 'tbl-order', rel_type: 'WRITES_TO', desc: 'Order Service writes order headers into ORDER_TABLE.'},
  {id: 'rel-12', src: 'svc-order', dst: 'fn-credit-eval', rel_type: 'CALLS', desc: 'Order Service invokes EVALUATE_CREDIT_LIMIT before checkout.'},
  {id: 'rel-13', src: 'fn-credit-eval', dst: 'rule-credit-04', rel_type: 'IMPLEMENTS', desc: 'Credit evaluation function enforces CREDIT_RULE_04.'},
  {id: 'rel-14', src: 'fn-credit-eval', dst: 'fld-cust-tier', rel_type: 'USES', desc: 'Credit evaluation reads CUSTOMER_TIER thresholds.'},
  {id: 'rel-15', src: 'svc-order', dst: 'prg-payment', rel_type: 'TRIGGERS', desc: 'Order Service triggers Payment Module upon approval.'},
  {id: 'rel-16', src: 'prg-payment', dst: 'tbl-order', rel_type: 'READS_FROM', desc: 'Payment Module reads pending settlement rows from ORDER_TABLE.'},
  {id: 'rel-17', src: 'rpt-settlement', dst: 'prg-payment', rel_type: 'DEPENDS_ON', desc: 'Settlement reporting depends on Payment Module completion.'},
  {id: 'rel-18', src: 'rpt-settlement', dst: 'tbl-order', rel_type: 'DERIVES_FROM', desc: 'Settlement Report aggregates settled order figures from ORDER_TABLE.'},
  {id: 'rel-19', src: 'db-enterprise', dst: 'tbl-customer', rel_type: 'CONTAINS', desc: 'ENTERPRISE_CORE_DB hosts CUSTOMER_TABLE.'},
  {id: 'rel-20', src: 'db-enterprise', dst: 'tbl-order', rel_type: 'CONTAINS', desc: 'ENTERPRISE_CORE_DB hosts ORDER_TABLE.'},
  {id: 'rel-21', src: 'tbl-customer', dst: 'fld-cust-id', rel_type: 'CONTAINS', desc: 'CUSTOMER_TABLE defines CUSTOMER_ID primary key.'},
  {id: 'rel-22', src: 'tbl-customer', dst: 'fld-cust-tier', rel_type: 'CONTAINS', desc: 'CUSTOMER_TABLE defines CUSTOMER_TIER column.'},
  {id: 'rel-23', src: 'tbl-order', dst: 'fld-cust-id', rel_type: 'REFERENCES', desc: 'ORDER_TABLE foreign key references CUSTOMER_ID.'}
] AS rel
MATCH (s:Entity {uid: ws_id + ':' + rel.src})
MATCH (t:Entity {uid: ws_id + ':' + rel.dst})
MERGE (s)-[r:RELATES_TO {uid: ws_id + ':' + rel.id}]->(t)
SET r.id = rel.id,
    r.workspace_id = ws_id,
    r.relationship_type = rel.rel_type,
    r.description = rel.desc,
    r.is_demo = true,
    r.created_at = coalesce(r.created_at, datetime());
