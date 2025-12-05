/** Model selection component */

import React from 'react';
import { ModelInfo } from '../services/modelApi';

interface ModelSelectorProps {
  models: ModelInfo[];
  selectedModel: string;
  onModelSelect: (modelId: string) => void;
}

export const ModelSelector: React.FC<ModelSelectorProps> = ({
  models,
  selectedModel,
  onModelSelect,
}) => {
  return (
    <div className="model-selector">
      <label className="model-selector-label">选择AI模型</label>
      <div className="model-options">
        {models.map((model) => (
          <div
            key={model.id}
            className={`model-option ${selectedModel === model.id ? 'selected' : ''} ${!model.available ? 'disabled' : ''}`}
            onClick={() => model.available && onModelSelect(model.id)}
          >
            <input
              type="radio"
              name="model"
              value={model.id}
              checked={selectedModel === model.id}
              onChange={() => model.available && onModelSelect(model.id)}
              disabled={!model.available}
            />
            <div className="model-info">
              <div className="model-name">{model.name}</div>
              <div className="model-description">{model.description}</div>
              {!model.available && (
                <div className="model-unavailable">不可用</div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

