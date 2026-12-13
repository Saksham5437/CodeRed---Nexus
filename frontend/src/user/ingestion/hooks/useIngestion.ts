import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ingestionService } from '@/user/ingestion/services/ingestionService';
export function useIngestionJobs(workspaceId: string) { return useQuery({ queryKey: ['ingestion', workspaceId], queryFn: () => ingestionService.list(workspaceId), enabled: Boolean(workspaceId), refetchInterval: 5000 }); }
export function useIngestionJob(jobId: string | null) { return useQuery({ queryKey: ['ingestion-job', jobId], queryFn: () => ingestionService.get(jobId as string), enabled: Boolean(jobId), refetchInterval: 3000 }); }
export function useSubmitIngestion(workspaceId: string) { const qc = useQueryClient(); return useMutation({ mutationFn: (file: File) => ingestionService.submit(workspaceId, file), onSuccess: () => void qc.invalidateQueries({ queryKey: ['ingestion', workspaceId] }) }); }
export function useApproveIngestion(workspaceId: string) { const qc = useQueryClient(); return useMutation({ mutationFn: ({ jobId, approve }: { jobId: string; approve: boolean }) => ingestionService.approve(jobId, approve), onSuccess: () => void qc.invalidateQueries({ queryKey: ['ingestion', workspaceId] }) }); }

