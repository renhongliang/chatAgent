/** Session list component */

import React, { useState } from 'react';
import { ChatSession } from '../models/ChatSession';
import { SessionItem } from './SessionItem';

interface SessionListProps {
  sessions: ChatSession[];
  activeSessionId?: string;
  onSessionSelect: (sessionId: string) => void;
  onSessionDelete: (sessionId: string) => void;
  onSessionCreate: () => void;
  onTitleChange?: (sessionId: string, newTitle: string) => void;
  collapsed?: boolean;
  onToggleCollapse?: () => void;
  onShowSettings?: () => void;
}

export const SessionList: React.FC<SessionListProps> = ({
  sessions,
  activeSessionId,
  onSessionSelect,
  onSessionDelete,
  onSessionCreate,
  onTitleChange,
  collapsed = false,
  onToggleCollapse,
  onShowSettings,
}) => {
  return (
    <div className={`session-list ${collapsed ? 'collapsed' : ''}`}>
      <div className="session-list-header">
        <div className="session-list-header-left">
          {collapsed ? (
            <div className="session-collapsed-actions">
              <button
                className="session-collapse-btn"
                onClick={onToggleCollapse}
                title="展开会话列表"
              >
                ▶
              </button>
              <button
                className="session-create-icon-btn"
                onClick={onSessionCreate}
                title="新建会话"
              >
                +
              </button>
            </div>
          ) : (
            <>
              <button
                className="session-collapse-btn"
                onClick={onToggleCollapse}
                title="折叠会话列表"
              >
                ▼
              </button>
              <h3>会话列表</h3>
            </>
          )}
        </div>
      </div>
      {!collapsed && (
        <div className="session-list-header-actions">
          <button
            className="session-create-btn"
            onClick={onSessionCreate}
            title="新建会话"
          >
            + 新建会话
          </button>
        </div>
      )}
      {!collapsed && (
        <>
          <div className="session-list-content">
            {sessions.length === 0 ? (
              <div className="session-empty">
                <p>还没有会话</p>
                <p>点击"新建会话"开始聊天</p>
              </div>
            ) : (
              sessions.map((session) => (
                <SessionItem
                  key={session.id}
                  session={session}
                  isActive={session.id === activeSessionId}
                  onSelect={onSessionSelect}
                  onDelete={onSessionDelete}
                  onTitleChange={onTitleChange}
                />
              ))
            )}
          </div>
          <div className="session-list-footer">
            <button
              className="session-settings-btn"
              onClick={onShowSettings}
              title="设置"
            >
              ⚙️ 设置
            </button>
          </div>
        </>
      )}
    </div>
  );
};

