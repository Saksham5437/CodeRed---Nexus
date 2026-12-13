import { useCallback, useMemo, useState } from 'react';
import type {
  EntityType,
  GraphFilterState,
  RelationshipType,
  TraversalDirection,
} from '@/user/explorer/types/graph.types';

const INITIAL_FILTERS: GraphFilterState = {
  entityTypes: [],
  relationshipTypes: [],
  application: '',
  module: '',
  databaseName: '',
  direction: 'all',
  depth: 2,
};

export function useGraphFilters() {
  const [filters, setFilters] = useState<GraphFilterState>(INITIAL_FILTERS);

  const toggleEntityType = useCallback((entityType: EntityType) => {
    setFilters((prev) => {
      const exists = prev.entityTypes.includes(entityType);
      return {
        ...prev,
        entityTypes: exists
          ? prev.entityTypes.filter((item) => item !== entityType)
          : [...prev.entityTypes, entityType],
      };
    });
  }, []);

  const toggleRelationshipType = useCallback((relType: RelationshipType) => {
    setFilters((prev) => {
      const exists = prev.relationshipTypes.includes(relType);
      return {
        ...prev,
        relationshipTypes: exists
          ? prev.relationshipTypes.filter((item) => item !== relType)
          : [...prev.relationshipTypes, relType],
      };
    });
  }, []);

  const setApplication = useCallback((application: string) => {
    setFilters((prev) => ({ ...prev, application }));
  }, []);

  const setModule = useCallback((module: string) => {
    setFilters((prev) => ({ ...prev, module }));
  }, []);

  const setDatabaseName = useCallback((databaseName: string) => {
    setFilters((prev) => ({ ...prev, databaseName }));
  }, []);

  const setDirection = useCallback((direction: TraversalDirection) => {
    setFilters((prev) => ({ ...prev, direction }));
  }, []);

  const setDepth = useCallback((depth: number) => {
    setFilters((prev) => ({ ...prev, depth: Math.max(1, Math.min(5, depth)) }));
  }, []);

  const clearAllFilters = useCallback(() => {
    setFilters(INITIAL_FILTERS);
  }, []);

  const hasActiveFilters = useMemo(
    () =>
      filters.entityTypes.length > 0 ||
      filters.relationshipTypes.length > 0 ||
      Boolean(filters.application) ||
      Boolean(filters.module) ||
      Boolean(filters.databaseName) ||
      filters.direction !== 'all' ||
      filters.depth !== 2,
    [filters],
  );

  return {
    filters,
    hasActiveFilters,
    toggleEntityType,
    toggleRelationshipType,
    setApplication,
    setModule,
    setDatabaseName,
    setDirection,
    setDepth,
    clearAllFilters,
  };
}
