/** Basic information settings component */

import React, { useState, useEffect } from 'react';
import * as settingsService from '../services/settingsService';
import { DEFAULT_SETTINGS } from '../models/UserSettings';

export const BasicInfoSettings: React.FC = () => {
  const [productName, setProductName] = useState(DEFAULT_SETTINGS.productName);
  const [userName, setUserName] = useState(DEFAULT_SETTINGS.userName);
  const [agentName, setAgentName] = useState(DEFAULT_SETTINGS.agentName);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = () => {
    setProductName(settingsService.getProductName());
    setUserName(settingsService.getUserName());
    setAgentName(settingsService.getAgentName());
  };

  const handleProductNameChange = (value: string) => {
    setProductName(value);
    settingsService.setProductName(value);
  };

  const handleUserNameChange = (value: string) => {
    setUserName(value);
    settingsService.setUserName(value);
  };

  const handleAgentNameChange = (value: string) => {
    setAgentName(value);
    settingsService.setAgentName(value);
  };

  return (
    <div className="basic-info-settings">
      <div className="basic-info-field">
        <label className="basic-info-label">产品信息</label>
        <input
          type="text"
          className="basic-info-input"
          value={productName}
          onChange={(e) => handleProductNameChange(e.target.value)}
          placeholder="请输入产品信息"
        />
      </div>
      <div className="basic-info-field">
        <label className="basic-info-label">用户信息</label>
        <input
          type="text"
          className="basic-info-input"
          value={userName}
          onChange={(e) => handleUserNameChange(e.target.value)}
          placeholder="请输入用户信息"
        />
      </div>
      <div className="basic-info-field">
        <label className="basic-info-label">智能体名称</label>
        <input
          type="text"
          className="basic-info-input"
          value={agentName}
          onChange={(e) => handleAgentNameChange(e.target.value)}
          placeholder="请输入智能体名称"
        />
      </div>
    </div>
  );
};

