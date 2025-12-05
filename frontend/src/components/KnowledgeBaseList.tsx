/** Knowledge base list component */

import React, { useEffect, useState } from 'react';
import { KnowledgeBaseInfo } from '../services/knowledgeBaseApi';
import * as knowledgeBaseApi from '../services/knowledgeBaseApi';
import * as settingsService from '../services/settingsService';

interface KnowledgeBaseListProps {
  onSelect?: (kbId: string) => void;
}

export const KnowledgeBaseList: React.FC<KnowledgeBaseListProps> = ({ onSelect }) => {
  const [knowledgeBases, setKnowledgeBases] = useState<KnowledgeBaseInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeKbIds, setActiveKbIds] = useState<string[]>([]);

  useEffect(() => {
    loadKnowledgeBases();
    loadActiveKnowledgeBases();
  }, []);

  const loadKnowledgeBases = async () => {
    try {
      setLoading(true);
      const response = await knowledgeBaseApi.listKnowledgeBases();
      setKnowledgeBases(response.knowledge_bases);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载知识库列表失败');
    } finally {
      setLoading(false);
    }
  };

  const loadActiveKnowledgeBases = () => {
    setActiveKbIds(settingsService.getActiveKnowledgeBases());
  };

  const handleToggleActive = (kbId: string) => {
    settingsService.toggleKnowledgeBase(kbId);
    loadActiveKnowledgeBases();
  };

  const handleDelete = async (kbId: string) => {
    if (!window.confirm('确定要删除这个知识库吗？')) {
      return;
    }

    try {
      await knowledgeBaseApi.deleteKnowledgeBase(kbId);
      await loadKnowledgeBases();
      // Remove from active list if it was active
      if (activeKbIds.includes(kbId)) {
        settingsService.setActiveKnowledgeBases(
          activeKbIds.filter(id => id !== kbId)
        );
        loadActiveKnowledgeBases();
      }
    } catch (err) {
      alert(err instanceof Error ? err.message : '删除知识库失败');
    }
  };

  const getStatusLabel = (status: string) => {
    const statusMap: Record<string, string> = {
      pending: '等待处理',
      processing: '处理中',
      ready: '就绪',
      error: '错误',
    };
    return statusMap[status] || status;
  };

  const getStatusClass = (status: string) => {
    return `kb-status kb-status-${status}`;
  };

  if (loading) {
    return <div className="kb-list-loading">加载中...</div>;
  }

  if (error) {
    return <div className="kb-list-error">错误: {error}</div>;
  }

  return (
    <div className="knowledge-base-list">
      <div className="kb-list-header">
        <h3>知识库列表</h3>
        <button onClick={loadKnowledgeBases} className="kb-refresh-btn">
          刷新
        </button>
      </div>
      {knowledgeBases.length === 0 ? (
        <div className="kb-empty">还没有知识库</div>
      ) : (
        <div className="kb-list-content">
          {knowledgeBases.map((kb) => (
            <div key={kb.id} className="kb-item">
              <div className="kb-item-header">
                <div className="kb-item-info">
                  <div className="kb-name">{kb.name}</div>
                  <div className={getStatusClass(kb.status)}>
                    {getStatusLabel(kb.status)}
                  </div>
                </div>
                <button
                  className="kb-delete-btn"
                  onClick={() => handleDelete(kb.id)}
                  title="删除知识库"
                >
                  ×
                </button>
              </div>
              {kb.description && (
                <div className="kb-description">{kb.description}</div>
              )}
              <div className="kb-item-footer">
                <label className="kb-active-toggle">
                  <input
                    type="checkbox"
                    checked={activeKbIds.includes(kb.id)}
                    onChange={() => handleToggleActive(kb.id)}
                    disabled={kb.status !== 'ready'}
                  />
                  {activeKbIds.includes(kb.id) ? '已激活' : '未激活'}
                </label>
                {kb.document_count !== undefined && (
                  <span className="kb-doc-count">
                    {kb.document_count} 个文档
                  </span>
                )}
                {onSelect && (
                  <button
                    className="kb-view-btn"
                    onClick={() => onSelect(kb.id)}
                  >
                    查看详情
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

