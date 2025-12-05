/** Message model */

export interface Message {
  id: string;
  sessionId: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: Array<{
    content: string;
    score: number;
    metadata: Record<string, any>;
    knowledge_base_id: string;
  }>;
}

