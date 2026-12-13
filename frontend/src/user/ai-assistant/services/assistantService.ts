import { apiClient } from '@/services/apiClient';
import type { AssistantQueryResponse, AssistantSuggestions, ConversationList } from '@/user/ai-assistant/types/assistant.types';

export const assistantService = {
  suggestions: (workspaceId: string) => apiClient.get<AssistantSuggestions>('/assistant/suggestions', { query: { workspace_id: workspaceId } }),
  conversations: (workspaceId: string) => apiClient.get<ConversationList>('/assistant/conversations', { query: { workspace_id: workspaceId } }),
  query: (input: { workspace_id: string; question: string; conversation_id?: string; max_depth: number }) => apiClient.post<AssistantQueryResponse>('/assistant/query', input),
};

