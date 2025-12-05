/** Chat page component with session management */

import React, { useState, useEffect } from 'react';
import { ChatInterface } from '../components/ChatInterface';
import { SessionList } from '../components/SessionList';
import { SettingsPage } from './SettingsPage';
import { ChatSession } from '../models/ChatSession';
import { Message } from '../models/Message';
import * as sessionService from '../services/sessionService';

export const ChatPage: React.FC = () => {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | undefined>();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [showSettings, setShowSettings] = useState(false);

  // Load sessions on mount
  useEffect(() => {
    const loadedSessions = sessionService.getAllSessions();
    setSessions(loadedSessions);
    
    // Set active session to the most recent one, or create a new one
    if (loadedSessions.length > 0) {
      setActiveSessionId(loadedSessions[0].id);
    } else {
      const newSession = sessionService.createSession();
      setActiveSessionId(newSession.id);
      setSessions([newSession]);
    }
  }, []);

  // Update sessions when they change
  useEffect(() => {
    const loadedSessions = sessionService.getAllSessions();
    setSessions(loadedSessions);
  }, [activeSessionId]);

  const handleCreateSession = () => {
    const newSession = sessionService.createSession();
    setActiveSessionId(newSession.id);
    setSessions(sessionService.getAllSessions());
  };

  const handleSelectSession = (sessionId: string) => {
    setActiveSessionId(sessionId);
  };

  const handleDeleteSession = (sessionId: string) => {
    sessionService.deleteSession(sessionId);
    const updatedSessions = sessionService.getAllSessions();
    setSessions(updatedSessions);
    
    // If deleted session was active, switch to another or create new
    if (sessionId === activeSessionId) {
      if (updatedSessions.length > 0) {
        setActiveSessionId(updatedSessions[0].id);
      } else {
        const newSession = sessionService.createSession();
        setActiveSessionId(newSession.id);
        setSessions([newSession]);
      }
    }
  };

  const handleTitleChange = (sessionId: string, newTitle: string) => {
    sessionService.updateSessionTitle(sessionId, newTitle);
    setSessions(sessionService.getAllSessions());
  };

  const handleMessageSent = (message: Message) => {
    // Message is already saved by ChatInterface
    // Just refresh sessions to update last message preview
    setSessions(sessionService.getAllSessions());
  };

  if (!activeSessionId) {
    return <div>加载中...</div>;
  }

  return (
    <div className="chat-page">
      {showSettings ? (
        <div className="settings-overlay">
          <SettingsPage onClose={() => setShowSettings(false)} />
        </div>
      ) : (
        <div className="chat-page-layout">
          <div className={`chat-page-sidebar ${sidebarCollapsed ? 'collapsed' : ''}`}>
            <SessionList
              sessions={sessions}
              activeSessionId={activeSessionId}
              onSessionSelect={handleSelectSession}
              onSessionDelete={handleDeleteSession}
              onSessionCreate={handleCreateSession}
              onTitleChange={handleTitleChange}
              collapsed={sidebarCollapsed}
              onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
              onShowSettings={() => setShowSettings(true)}
            />
          </div>
          <div className="chat-page-main">
            <ChatInterface
              sessionId={activeSessionId}
              onMessageSent={handleMessageSent}
            />
          </div>
        </div>
      )}
    </div>
  );
};
