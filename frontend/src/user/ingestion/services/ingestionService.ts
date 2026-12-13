import { apiClient } from '@/services/apiClient';
import type { IngestionJob, IngestionList } from '@/user/ingestion/types/ingestion.types';
export const ingestionService = {
  list: (workspaceId: string) => apiClient.get<IngestionList>('/ingestion/jobs', { query: { workspace_id: workspaceId } }),
  get: (jobId: string) => apiClient.get<IngestionJob>(`/ingestion/jobs/${jobId}`),
  submit: (workspaceId: string, file: File) => { const form = new FormData(); form.append('file', file); return apiClient.post<IngestionJob>(`/ingestion/jobs?workspace_id=${encodeURIComponent(workspaceId)}`, form); },
  approve: (jobId: string, approve: boolean, comment = '') => apiClient.post<IngestionJob>(`/ingestion/jobs/${jobId}/approval`, { approve, comment }),
};

