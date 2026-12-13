"""Validated, strictly parameterized Cypher query templates for Neo4j."""

OVERVIEW_NODES = """
MATCH (n:Entity {workspace_id: $workspace_id})
WHERE ($entity_types IS NULL OR n.entity_type IN $entity_types)
RETURN n
ORDER BY n.abstraction_level ASC, n.name ASC
LIMIT $limit
"""

EDGES_BETWEEN_NODE_IDS = """
MATCH (s:Entity {workspace_id: $workspace_id})-[r:RELATES_TO {workspace_id: $workspace_id}]->(t:Entity {workspace_id: $workspace_id})
WHERE s.id IN $node_ids AND t.id IN $node_ids
  AND ($relationship_types IS NULL OR r.relationship_type IN $relationship_types)
RETURN properties(r) AS r, s.id AS source_id, t.id AS target_id
LIMIT $limit
"""

LIST_NODES_PAGINATED = """
MATCH (n:Entity {workspace_id: $workspace_id})
WHERE ($entity_types IS NULL OR n.entity_type IN $entity_types)
  AND ($application IS NULL OR n.application = $application)
  AND ($module IS NULL OR n.module = $module)
  AND ($database_name IS NULL OR n.database_name = $database_name)
  AND ($search IS NULL OR toLower(n.name) CONTAINS toLower($search) OR toLower(coalesce(n.description, '')) CONTAINS toLower($search))
RETURN n
ORDER BY n.abstraction_level ASC, n.name ASC
SKIP $offset
LIMIT $limit
"""

COUNT_NODES_FILTERED = """
MATCH (n:Entity {workspace_id: $workspace_id})
WHERE ($entity_types IS NULL OR n.entity_type IN $entity_types)
  AND ($application IS NULL OR n.application = $application)
  AND ($module IS NULL OR n.module = $module)
  AND ($database_name IS NULL OR n.database_name = $database_name)
  AND ($search IS NULL OR toLower(n.name) CONTAINS toLower($search) OR toLower(coalesce(n.description, '')) CONTAINS toLower($search))
RETURN count(n) AS total
"""

GET_NODE_BY_ID = """
MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id})
RETURN n
LIMIT 1
"""

GET_NODE_INCIDENT_EDGES = """
MATCH (n:Entity {workspace_id: $workspace_id, id: $node_id})
OPTIONAL MATCH (n)-[out_r:RELATES_TO {workspace_id: $workspace_id}]->(out_n:Entity {workspace_id: $workspace_id})
OPTIONAL MATCH (in_n:Entity {workspace_id: $workspace_id})-[in_r:RELATES_TO {workspace_id: $workspace_id}]->(n)
RETURN n,
       collect(DISTINCT {rel: properties(out_r), src: n.id, dst: out_n.id, neighbor: out_n}) AS outgoing,
       collect(DISTINCT {rel: properties(in_r), src: in_n.id, dst: n.id, neighbor: in_n}) AS incoming
"""

LIST_RELATIONSHIPS_PAGINATED = """
MATCH (s:Entity {workspace_id: $workspace_id})-[r:RELATES_TO {workspace_id: $workspace_id}]->(t:Entity {workspace_id: $workspace_id})
WHERE ($relationship_types IS NULL OR r.relationship_type IN $relationship_types)
RETURN properties(r) AS r, s.id AS source_id, t.id AS target_id
ORDER BY r.relationship_type ASC, s.name ASC
SKIP $offset
LIMIT $limit
"""

COUNT_RELATIONSHIPS_FILTERED = """
MATCH (s:Entity {workspace_id: $workspace_id})-[r:RELATES_TO {workspace_id: $workspace_id}]->(t:Entity {workspace_id: $workspace_id})
WHERE ($relationship_types IS NULL OR r.relationship_type IN $relationship_types)
RETURN count(r) AS total
"""

SEARCH_NODES = """
MATCH (n:Entity {workspace_id: $workspace_id})
WHERE ($entity_types IS NULL OR n.entity_type IN $entity_types)
  AND (
    toLower(n.name) CONTAINS toLower($search_query)
    OR toLower(coalesce(n.description, '')) CONTAINS toLower($search_query)
    OR toLower(n.id) CONTAINS toLower($search_query)
  )
RETURN n
ORDER BY CASE WHEN toLower(n.name) STARTS WITH toLower($search_query) THEN 0 ELSE 1 END, n.abstraction_level ASC, n.name ASC
LIMIT $limit
"""

WORKSPACE_GRAPH_SNAPSHOT = """
MATCH (n:Entity {workspace_id: $workspace_id})
WITH collect(n)[0..$node_limit] AS nodes
UNWIND nodes AS s
OPTIONAL MATCH (s)-[r:RELATES_TO {workspace_id: $workspace_id}]->(t:Entity {workspace_id: $workspace_id})
WHERE t IN nodes
RETURN nodes, collect(DISTINCT {rel: properties(r), src: s.id, dst: t.id}) AS edges
"""

GRAPH_STATISTICS = """
MATCH (n:Entity {workspace_id: $workspace_id})
WITH count(n) AS total_nodes,
     collect(n.entity_type) AS entity_types,
     collect(DISTINCT n.application) AS apps,
     collect(DISTINCT n.module) AS mods,
     collect(DISTINCT n.database_name) AS dbs,
     any(x IN collect(coalesce(n.is_demo, false)) WHERE x = true) AS has_demo
OPTIONAL MATCH (:Entity {workspace_id: $workspace_id})-[r:RELATES_TO {workspace_id: $workspace_id}]->(:Entity {workspace_id: $workspace_id})
RETURN total_nodes,
       count(r) AS total_relationships,
       entity_types,
       collect(r.relationship_type) AS relationship_types,
       apps,
       mods,
       dbs,
       has_demo
"""

LIST_WORKSPACE_ENTITY_IDS = """
MATCH (n:Entity {workspace_id: $workspace_id})
RETURN collect(n.id) AS ids
"""

PUBLISH_INGESTION = """
UNWIND $entities AS node
MERGE (e:Entity {uid: $workspace_id + ':' + node.id})
SET e.id = node.id, e.workspace_id = $workspace_id,
    e.name = coalesce(node.name, e.name),
    e.entity_type = node.entity_type,
    e.description = coalesce(node.description, e.description, ''),
    e.metadata = node.metadata_json,
    e.source = $source_name,
    e.ingestion_version = $version
WITH collect(e) AS created
UNWIND $relationships AS rel
MATCH (s:Entity {uid: $workspace_id + ':' + rel.source_id})
MATCH (t:Entity {uid: $workspace_id + ':' + rel.target_id})
MERGE (s)-[r:RELATES_TO {uid: $workspace_id + ':' + rel.id}]->(t)
SET r.id = rel.id, r.workspace_id = $workspace_id,
    r.relationship_type = rel.relationship_type,
    r.metadata = rel.metadata_json,
    r.source = $source_name, r.ingestion_version = $version
RETURN size(created) AS entity_count, count(r) AS relationship_count
"""

MERGE_DEMO_NODES = """
WITH $workspace_id AS ws_id, $nodes AS nodes
UNWIND nodes AS node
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
    e.created_at = coalesce(e.created_at, datetime())
RETURN count(e) AS total
"""

MERGE_DEMO_RELATIONSHIPS = """
WITH $workspace_id AS ws_id, $relationships AS rels
UNWIND rels AS rel
MATCH (s:Entity {uid: ws_id + ':' + rel.src})
MATCH (t:Entity {uid: ws_id + ':' + rel.dst})
MERGE (s)-[r:RELATES_TO {uid: ws_id + ':' + rel.id}]->(t)
SET r.id = rel.id,
    r.workspace_id = ws_id,
    r.relationship_type = rel.rel_type,
    r.description = rel.desc,
    r.is_demo = true,
    r.created_at = coalesce(r.created_at, datetime())
RETURN count(r) AS total
"""
