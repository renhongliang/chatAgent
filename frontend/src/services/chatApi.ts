/** API client service for chat */

import * as settingsService from './settingsService';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatRequest {
  message: string;
  session_id?: string;
  streaming: boolean;
  model?: string;
  knowledge_base_ids?: string[];
  history?: ChatMessage[];
}

export interface ChatResponse {
  session_id: string;
  message_id: string;
  content: string;
  sources?: Array<{
    content: string;
    score: number;
    metadata: Record<string, any>;
    knowledge_base_id: string;
  }>;
  timestamp: string;
}

export interface ChatStreamChunk {
  chunk: string;
  done: boolean;
  message_id: string;
  session_id: string;
}

/**
 * Send a chat message (non-streaming)
 */
export async function sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
  // Apply user settings
  const settings = settingsService.getSettings();
  const finalRequest = {
    ...request,
    model: request.model || settings.selectedModel,
    streaming: request.streaming ?? settings.streamingEnabled,
    knowledge_base_ids: request.knowledge_base_ids || settings.activeKnowledgeBases,
  };

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(finalRequest),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message || 'Failed to send chat message');
  }

  return response.json();
}

/**
 * Send a chat message (streaming) using fetch with ReadableStream
 */
export async function sendChatMessageStream(
  request: ChatRequest,
  onChunk: (chunk: ChatStreamChunk) => void,
  onError: (error: Error) => void,
  onComplete: () => void
): Promise<() => void> {
  let abortController: AbortController | null = new AbortController();

  try {
    // Apply user settings
    const settings = settingsService.getSettings();
    const finalRequest = {
      ...request,
      model: request.model || settings.selectedModel,
      streaming: true,
      knowledge_base_ids: request.knowledge_base_ids || settings.activeKnowledgeBases,
    };

    const response = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(finalRequest),
      signal: abortController.signal,
    });

    if (!response.ok) {
      throw new Error('Failed to start stream');
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('No response body reader available');
    }

    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();

      if (done) {
        onComplete();
        break;
      }

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            if (data.done) {
              onComplete();
              return () => {};
            } else {
              onChunk(data);
            }
          } catch (error) {
            // Skip invalid JSON lines
          }
        }
      }
    }

    return () => {
      abortController?.abort();
    };
  } catch (error) {
    if (error instanceof Error && error.name === 'AbortError') {
      // Aborted, ignore
      return () => {};
    }
    onError(error instanceof Error ? error : new Error('Stream error'));
    return () => {
      abortController?.abort();
    };
  }
}

