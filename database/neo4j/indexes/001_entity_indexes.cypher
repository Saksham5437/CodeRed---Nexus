// Neo4j 5.x Indexes for Workspace Isolation, Type Filtering, and Search
CREATE INDEX entity_workspace_idx IF NOT EXISTS
FOR (e:Entity)
ON (e.workspace_id);

CREATE INDEX entity_workspace_type_idx IF NOT EXISTS
FOR (e:Entity)
ON (e.workspace_id, e.entity_type);

CREATE INDEX entity_workspace_level_idx IF NOT EXISTS
FOR (e:Entity)
ON (e.workspace_id, e.abstraction_level);

CREATE INDEX entity_name_idx IF NOT EXISTS
FOR (e:Entity)
ON (e.name);
