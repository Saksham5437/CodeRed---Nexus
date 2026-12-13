// Neo4j 5.x Uniqueness Constraints for Enterprise Knowledge Graph Entities
CREATE CONSTRAINT entity_uid_unique IF NOT EXISTS
FOR (e:Entity)
REQUIRE e.uid IS UNIQUE;
