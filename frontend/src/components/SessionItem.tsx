/** Session item component */

import React, { useState } from 'react';
import { ChatSession } from '../models/ChatSession';

interface SessionItemProps {
  session: ChatSession;
  isActive: boolean;
  onSelect: (sessionId: string) => void;
  onDelete: (sessionId: string) => void;
  onTitleChange?: (sessionId: string, newTitle: string) => void;
}

export const SessionItem: React.FC<SessionItemProps> = ({
  session,
  isActive,
  onSelect,
  onDelete,
  onTitleChange,
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedTitle, setEditedTitle] = useState(session.title);

  const handleTitleSubmit = () => {
    if (editedTitle.trim() && editedTitle !== session.title) {
      onTitleChange?.(session.id, editedTitle.trim());
    }
    setIsEditing(false);
  };

  const handleTitleCancel = () => {
    setEditedTitle(session.title);
    setIsEditing(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleTitleSubmit();
    } else if (e.key === 'Escape') {
      handleTitleCancel();
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return '刚刚';
    if (diffMins < 60) return `${diffMins}分钟前`;
    if (diffHours < 24) return `${diffHours}小时前`;
    if (diffDays < 7) return `${diffDays}天前`;
    return date.toLocaleDateString('zh-CN');
  };

  return (
    <div
      className={`session-item ${isActive ? 'active' : ''}`}
      onClick={() => onSelect(session.id)}
    >
      <div className="session-item-header">
        {isEditing ? (
          <input
            type="text"
            value={editedTitle}
            onChange={(e) => setEditedTitle(e.target.value)}
            onBlur={handleTitleSubmit}
            onKeyDown={handleKeyDown}
            className="session-title-input"
            autoFocus
          />
        ) : (
          <div className="session-title-wrapper">
            <div
              className="session-title"
              onDoubleClick={() => setIsEditing(true)}
              title="双击编辑标题"
            >
              {session.title}
            </div>
            <button
              className="session-rename-btn"
              onClick={(e) => {
                e.stopPropagation();
                setIsEditing(true);
              }}
              title="重命名会话"
            >
              ✎
            </button>
          </div>
        )}
        <button
          className="session-delete-btn"
          onClick={(e) => {
            e.stopPropagation();
            if (window.confirm('确定要删除这个会话吗？')) {
              onDelete(session.id);
            }
          }}
          title="删除会话"
        >
          ×
        </button>
      </div>
      {session.lastMessage && (
        <div className="session-preview">
          {session.lastMessage.length > 50
            ? `${session.lastMessage.substring(0, 50)}...`
            : session.lastMessage}
        </div>
      )}
      <div className="session-meta">
        <span className="session-time">{formatDate(session.updatedAt)}</span>
        {session.messageCount > 0 && (
          <span className="session-count">{session.messageCount} 条消息</span>
        )}
      </div>
    </div>
  );
};

