/** User settings model */

export interface UserSettings {
  selectedModel: string; // 'deepseek', 'qwen', 'ollama'
  modelConfig: {
    deepseek?: {
      apiKey?: string;
      baseUrl?: string;
      model?: string;
    };
    qwen?: {
      apiKey?: string;
      baseUrl?: string;
      model?: string;
    };
    ollama?: {
      baseUrl?: string;
      model?: string;
    };
  };
  activeKnowledgeBases: string[]; // List of knowledge base IDs
  streamingEnabled: boolean;
  // Basic information settings
  productName: string; // Product information
  userName: string; // User information
  agentName: string; // Agent name
  updatedAt: string;
}

export const DEFAULT_SETTINGS: UserSettings = {
  selectedModel: 'deepseek',
  modelConfig: {},
  activeKnowledgeBases: [],
  streamingEnabled: true,
  productName: '客服支持智能体',
  userName: '您',
  agentName: '小甜甜',
  updatedAt: new Date().toISOString(),
};

