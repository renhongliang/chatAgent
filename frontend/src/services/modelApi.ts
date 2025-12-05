/** API client service for models */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export interface ModelInfo {
  id: string;
  name: string;
  description: string;
  available: boolean;
  config?: Record<string, any>;
}

export interface ModelListResponse {
  models: ModelInfo[];
}

/**
 * List all available models
 */
export async function listModels(): Promise<ModelListResponse> {
  const response = await fetch(`${API_BASE_URL}/models`);

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || error.message || '获取模型列表失败');
  }

  return response.json();
}

