/** API client service for knowledge bases */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export interface KnowledgeBaseInfo {
  id: string;
  name: string;
  status: string;
  created_at: string;
  file_type?: string;
  description?: string;
  document_count?: number;
}

export interface KnowledgeBase {
  id: string;
  name: string;
  description?: string;
  status: string;
  file_path?: string;
  file_type?: string;
  vector_store_id: string;
  created_at: string;
  updated_at: string;
  metadata?: Record<string, any>;
}

export interface KnowledgeBaseListResponse {
  knowledge_bases: KnowledgeBaseInfo[];
  total: number;
}

/**
 * Create a new empty knowledge base
 */
export async function createKnowledgeBase(name?: string): Promise<KnowledgeBaseInfo> {
  const formData = new FormData();
  if (name) {
    formData.append('name', name);
  }

  const response = await fetch(`${API_BASE_URL}/knowledge-bases`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || error.message || '创建知识库失败');
  }

  return response.json();
}

/**
 * Add a document to an existing knowledge base
 */
export async function addDocumentToKnowledgeBase(kbId: string, file: File): Promise<KnowledgeBaseInfo> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/knowledge-bases/${kbId}/documents`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || error.message || '添加文档失败');
  }

  return response.json();
}

/**
 * List all knowledge bases
 */
export async function listKnowledgeBases(): Promise<KnowledgeBaseListResponse> {
  const response = await fetch(`${API_BASE_URL}/knowledge-bases`);

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || error.message || '获取知识库列表失败');
  }

  return response.json();
}

/**
 * Get knowledge base details
 */
export async function getKnowledgeBase(kbId: string): Promise<KnowledgeBase> {
  const response = await fetch(`${API_BASE_URL}/knowledge-bases/${kbId}`);

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('知识库不存在');
    }
    const error = await response.json();
    throw new Error(error.detail || error.message || '获取知识库详情失败');
  }

  return response.json();
}

/**
 * Delete a knowledge base
 */
export async function deleteKnowledgeBase(kbId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/knowledge-bases/${kbId}`, {
    method: 'DELETE',
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || error.message || '删除知识库失败');
  }
}

