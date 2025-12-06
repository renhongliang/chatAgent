/** Knowledge base upload component */

import React, { useState, useEffect } from 'react';
import * as knowledgeBaseApi from '../services/knowledgeBaseApi';

interface KnowledgeBaseUploadProps {
  onUploadSuccess?: () => void;
}

export const KnowledgeBaseUpload: React.FC<KnowledgeBaseUploadProps> = ({
  onUploadSuccess,
}) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [knowledgeBases, setKnowledgeBases] = useState<knowledgeBaseApi.KnowledgeBaseInfo[]>([]);
  const [selectedKbId, setSelectedKbId] = useState<string>('');
  const [newKbName, setNewKbName] = useState<string>('');
  const [creatingKb, setCreatingKb] = useState(false);

  // Load knowledge bases on mount
  useEffect(() => {
    loadKnowledgeBases();
  }, []);

  const loadKnowledgeBases = async () => {
    try {
      const response = await knowledgeBaseApi.listKnowledgeBases();
      setKnowledgeBases(response.knowledge_bases);
      // Auto-select first knowledge base if available
      if (response.knowledge_bases.length > 0 && !selectedKbId) {
        setSelectedKbId(response.knowledge_bases[0].id);
      }
    } catch (err) {
      console.error('Failed to load knowledge bases:', err);
    }
  };

  const handleCreateKnowledgeBase = async () => {
    if (!newKbName.trim()) {
      setError('请输入知识库名称');
      return;
    }

    try {
      setCreatingKb(true);
      setError(null);
      const newKb = await knowledgeBaseApi.createKnowledgeBase(newKbName.trim());
      setKnowledgeBases([...knowledgeBases, newKb]);
      setSelectedKbId(newKb.id);
      setNewKbName('');
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : '创建知识库失败');
    } finally {
      setCreatingKb(false);
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Check if knowledge base is selected
    if (!selectedKbId) {
      setError('请先选择或创建一个知识库');
      e.target.value = '';
      return;
    }

    // Validate file type
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!ext || !['pdf', 'txt', 'docx', 'md'].includes(ext)) {
      setError('不支持的文件类型。支持的类型: PDF, TXT, DOCX, MD');
      e.target.value = '';
      return;
    }

    // Validate file size (50MB)
    if (file.size > 50 * 1024 * 1024) {
      setError('文件大小超过限制 (50MB)');
      e.target.value = '';
      return;
    }

    try {
      setUploading(true);
      setError(null);
      setSuccess(false);

      await knowledgeBaseApi.addDocumentToKnowledgeBase(selectedKbId, file);
      setSuccess(true);
      onUploadSuccess?.();
      await loadKnowledgeBases(); // Refresh list

      // Reset file input
      e.target.value = '';
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="kb-upload">
      <h3>添加文档到知识库</h3>
      
      {/* Knowledge Base Selection */}
      <div className="kb-select-section">
        <label htmlFor="kb-select">选择知识库：</label>
        <select
          id="kb-select"
          value={selectedKbId}
          onChange={(e) => setSelectedKbId(e.target.value)}
          disabled={uploading || creatingKb}
          className="kb-select"
        >
          <option value="">-- 请选择知识库 --</option>
          {knowledgeBases.map((kb) => (
            <option key={kb.id} value={kb.id}>
              {kb.name} {kb.status === 'processing' ? '(处理中...)' : ''}
            </option>
          ))}
        </select>
      </div>

      {/* Create New Knowledge Base */}
      <div className="kb-create-section">
        <label htmlFor="kb-name-input">或创建新知识库：</label>
        <div className="kb-create-input-group">
          <input
            type="text"
            id="kb-name-input"
            value={newKbName}
            onChange={(e) => setNewKbName(e.target.value)}
            placeholder="输入知识库名称"
            disabled={uploading || creatingKb}
            className="kb-name-input"
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                handleCreateKnowledgeBase();
              }
            }}
          />
          <button
            onClick={handleCreateKnowledgeBase}
            disabled={uploading || creatingKb || !newKbName.trim()}
            className="kb-create-btn"
          >
            {creatingKb ? '创建中...' : '创建'}
          </button>
        </div>
      </div>

      {/* File Upload */}
      <div className="kb-upload-area">
        <input
          type="file"
          id="kb-file-input"
          accept=".pdf,.txt,.docx,.md"
          onChange={handleFileSelect}
          disabled={uploading || !selectedKbId}
          style={{ display: 'none' }}
        />
        <label 
          htmlFor="kb-file-input" 
          className={`kb-upload-label ${!selectedKbId ? 'disabled' : ''}`}
        >
          {uploading ? '上传中...' : selectedKbId ? '选择文件 (PDF, TXT, DOCX, MD)' : '请先选择知识库'}
        </label>
        {error && <div className="kb-upload-error">{error}</div>}
        {success && (
          <div className="kb-upload-success">文档添加成功！知识库正在处理中...</div>
        )}
      </div>
      
      <div className="kb-upload-hint">
        <p>支持的文件格式：PDF, TXT, DOCX, MD</p>
        <p>最大文件大小：50MB</p>
        <p>提示：选择一个知识库后，可以将多个文档添加到同一个知识库中</p>
      </div>
    </div>
  );
};

