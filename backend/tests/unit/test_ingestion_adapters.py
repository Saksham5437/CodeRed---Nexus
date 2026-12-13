from app.ingestion.adapters import parse_csv, parse_json, parse_sql_ddl
from app.ingestion.validation import validate_source


def test_json_parser_extracts_entities_and_relationships() -> None:
    parsed = parse_json(b'{"entities":[{"id":"t1","entity_type":"TABLE","name":"CUSTOMER"}],"relationships":[]}')
    assert parsed.entities[0].name == "CUSTOMER"


def test_json_parser_accepts_entity_id_alias_used_by_catalog_exports() -> None:
    parsed = parse_json(b'{"entities":[{"entity_id":"t1","entity_type":"TABLE","name":"CUSTOMER"}],"relationships":[]}')
    assert parsed.entities[0].id == "t1"


def test_csv_parser_supports_entity_rows() -> None:
    parsed = parse_csv(b"id,entity_type,name\nt1,TABLE,CUSTOMER\n")
    assert parsed.entities[0].id == "t1"


def test_sql_parser_builds_table_field_and_contains_relationship() -> None:
    parsed = parse_sql_ddl(b"CREATE TABLE customer (id INTEGER, name VARCHAR(80));")
    assert {item.entity_type for item in parsed.entities} == {"TABLE", "FIELD"}
    assert parsed.relationships[0].relationship_type == "CONTAINS"


def test_validation_rejects_unresolved_relationship_endpoint() -> None:
    parsed = parse_json(b'{"entities":[{"id":"t1","entity_type":"TABLE","name":"CUSTOMER"}],"relationships":[{"source_id":"t1","target_id":"missing","relationship_type":"USES"}]}')
    _, relationships = validate_source(parsed, set())
    assert relationships[0]["status"] == "error"
    assert "unresolved" in relationships[0]["errors"][0]
