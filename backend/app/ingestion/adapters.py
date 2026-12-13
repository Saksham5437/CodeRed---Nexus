import csv
import io
import json
import re
import uuid
from dataclasses import dataclass, field
from typing import Any

from app.graph.models import EntityType, RelationshipType

SUPPORTED_FORMATS = {"csv", "json", "sql"}


@dataclass
class CandidateEntity:
    id: str
    entity_type: str
    name: str
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CandidateRelationship:
    id: str
    source_id: str
    target_id: str
    relationship_type: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedSource:
    entities: list[CandidateEntity]
    relationships: list[CandidateRelationship]


def _entity(raw: dict[str, Any], source: str) -> CandidateEntity:
    entity_type = str(raw.get("entity_type", "")).upper().strip()
    entity_id = str(raw.get("id") or raw.get("entity_id") or "").strip()
    name = str(raw.get("name", entity_id)).strip()
    if not entity_id or not name or entity_type not in {item.value for item in EntityType}:
        raise ValueError(f"{source}: entity requires a supported entity_type, id, and name")
    return CandidateEntity(entity_id, entity_type, name, str(raw.get("description", "")), dict(raw.get("metadata") or {}))


def _relationship(raw: dict[str, Any], source: str) -> CandidateRelationship:
    rel_type = str(raw.get("relationship_type", "")).upper().strip()
    source_id = str(raw.get("source_id", "")).strip()
    target_id = str(raw.get("target_id", "")).strip()
    if not source_id or not target_id or rel_type not in {item.value for item in RelationshipType}:
        raise ValueError(f"{source}: relationship requires source_id, target_id, and a supported relationship_type")
    rel_id = str(raw.get("id") or f"{source_id}:{rel_type}:{target_id}")
    return CandidateRelationship(rel_id, source_id, target_id, rel_type, dict(raw.get("metadata") or {}))


def parse_json(content: bytes) -> ParsedSource:
    raw = json.loads(content.decode("utf-8-sig"))
    if not isinstance(raw, dict):
        raise ValueError("JSON root must be an object with entities and relationships arrays")
    return ParsedSource([_entity(item, "JSON") for item in raw.get("entities", [])], [_relationship(item, "JSON") for item in raw.get("relationships", [])])


def parse_csv(content: bytes) -> ParsedSource:
    rows = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
    if not rows:
        raise ValueError("CSV must contain a header and at least one record")
    entities: list[CandidateEntity] = []
    relationships: list[CandidateRelationship] = []
    for index, row in enumerate(rows, start=2):
        if row.get("relationship_type") or row.get("source_id") or row.get("target_id"):
            relationships.append(_relationship(row, f"CSV row {index}"))
        else:
            entities.append(_entity(row, f"CSV row {index}"))
    return ParsedSource(entities, relationships)


def parse_sql_ddl(content: bytes) -> ParsedSource:
    text = content.decode("utf-8-sig")
    entities: list[CandidateEntity] = []
    relationships: list[CandidateRelationship] = []
    starts = list(re.finditer(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"]?([\w.]+)[`\"]?\s*\(", text, re.IGNORECASE))
    for match in starts:
        body_start = match.end()
        depth = 1
        cursor = body_start
        while cursor < len(text) and depth:
            if text[cursor] == "(":
                depth += 1
            elif text[cursor] == ")":
                depth -= 1
            cursor += 1
        if depth:
            raise ValueError("SQL DDL contains an unclosed CREATE TABLE definition")
        body = text[body_start:cursor - 1]
        table = match.group(1).split(".")[-1]
        table_id = f"table:{table}"
        entities.append(CandidateEntity(table_id, EntityType.TABLE.value, table, metadata={"source_format": "sql"}))
        for definition in _split_sql_definitions(body):
            column_match = re.match(r"\s*[`\"]?(\w+)[`\"]?\s+(.+)$", definition.strip(), re.IGNORECASE | re.DOTALL)
            if column_match is None:
                continue
            column, data_type = column_match.group(1), column_match.group(2).strip()
            if column.upper() in {"PRIMARY", "FOREIGN", "UNIQUE", "CONSTRAINT", "CHECK"}:
                continue
            field_id = f"field:{table}.{column}"
            entities.append(CandidateEntity(field_id, EntityType.FIELD.value, column, metadata={"table": table, "data_type": data_type}))
            relationships.append(CandidateRelationship(f"contains:{table}:{column}", table_id, field_id, RelationshipType.CONTAINS.value))
        for fk in re.finditer(r"FOREIGN\s+KEY\s*\(\s*`?(\w+)`?\s*\)\s*REFERENCES\s+`?([\w.]+)`?\s*\(\s*`?(\w+)`?", body, re.IGNORECASE):
            relationships.append(CandidateRelationship(f"references:{table}:{fk.group(1)}:{fk.group(2)}:{fk.group(3)}", table_id, f"table:{fk.group(2).split('.')[-1]}", RelationshipType.REFERENCES.value))
    if not entities:
        raise ValueError("SQL DDL contains no supported CREATE TABLE definitions")
    return ParsedSource(entities, relationships)


def _split_sql_definitions(body: str) -> list[str]:
    parts: list[str] = []
    start = 0
    depth = 0
    for index, character in enumerate(body):
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
        elif character == "," and depth == 0:
            parts.append(body[start:index])
            start = index + 1
    parts.append(body[start:])
    return parts


def parse_source(content: bytes, extension: str) -> ParsedSource:
    extension = extension.lower().lstrip(".")
    if extension == "json":
        return parse_json(content)
    if extension == "csv":
        return parse_csv(content)
    if extension in {"sql", "ddl"}:
        return parse_sql_ddl(content)
    raise ValueError("Unsupported format. Supported formats: CSV, JSON, SQL DDL")

