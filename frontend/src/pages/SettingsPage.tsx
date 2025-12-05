/** Settings page component */

import React, { useEffect, useState } from 'react';
import { ModelSelector } from '../components/ModelSelector';
import { KnowledgeBaseList } from '../components/KnowledgeBaseList';
import { KnowledgeBaseUpload } from '../components/KnowledgeBaseUpload';
import { BasicInfoSettings } from '../components/BasicInfoSettings';
import * as modelApi from '../services/modelApi';
import * as settingsService from '../services/settingsService';
import { ModelInfo } from '../services/modelApi';

interface SettingsPageProps {
  onClose?: () => void;
}

export const SettingsPage: React.FC<SettingsPageProps> = ({ onClose }) => {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('deepseek');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadModels();
    loadSettings();
  }, []);

  const loadModels = async () => {
    try {
      const response = await modelApi.listModels();
      setModels(response.models);
    } catch (err) {
      console.error('Failed to load models:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadSettings = () => {
    setSelectedModel(settingsService.getSelectedModel());
  };

  const handleModelSelect = (modelId: string) => {
    settingsService.setSelectedModel(modelId);
    setSelectedModel(modelId);
  };

  const handleUploadSuccess = () => {
    // Refresh knowledge base list will be handled by KnowledgeBaseList component
  };

  return (
    <div className="settings-page">
      <div className="settings-header">
        <h1>设置</h1>
        {onClose && (
          <button
            className="settings-close-btn"
            onClick={onClose}
            title="关闭设置"
          >
            ×
          </button>
        )}
      </div>
      <div className="settings-content">
        <div className="settings-section">
          <h2>基本信息设置</h2>
          <BasicInfoSettings />
        </div>

        <div className="settings-section">
          <h2>模型设置</h2>
          {loading ? (
            <div>加载中...</div>
          ) : (
            <ModelSelector
              models={models}
              selectedModel={selectedModel}
              onModelSelect={handleModelSelect}
            />
          )}
        </div>

        <div className="settings-section">
          <h2>知识库管理</h2>
          <KnowledgeBaseUpload onUploadSuccess={handleUploadSuccess} />
          <KnowledgeBaseList />
        </div>
      </div>
    </div>
  );
};

