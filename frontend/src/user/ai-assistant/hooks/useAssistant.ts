import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { assistantService } from '@/user/ai-assistant/services/assistantService';

export function useAssistantSuggestions(workspaceId: string) { return useQuery({ queryKey: ['assistant-suggestions', workspaceId], queryFn: () => assistantService.suggestions(workspaceId), enabled: Boolean(workspaceId), staleTime: 30_000 }); }
export function useAssistantConversations(workspaceId: string) { return useQuery({ queryKey: ['assistant-conversations', workspaceId], queryFn: () => assistantService.conversations(workspaceId), enabled: Boolean(workspaceId), staleTime: 15_000 }); }
export function useAssistantQuery(workspaceId: string) { const queryClient = useQueryClient(); return useMutation({ mutationFn: (input: { question: string; conversationId?: string; maxDepth: number }) => assistantService.query({ workspace_id: workspaceId, question: input.question, ...(input.conversationId ? { conversation_id: input.conversationId } : {}), max_depth: input.maxDepth }), onSuccess: () => void queryClient.invalidateQueries({ queryKey: ['assistant-conversations', workspaceId] }) }); }

