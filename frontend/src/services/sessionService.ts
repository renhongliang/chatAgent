/** Session management service */

import { ChatSession } from '../models/ChatSession';
import { Message } from '../models/Message';
import * as sessionStorage from './sessionStorage';
import * as settingsService from './settingsService';

/**
 * Create a new chat session
 */
export function createSession(title?: string): ChatSession {
  const now = new Date().toISOString();
  const session: ChatSession = {
    id: crypto.randomUUID(),
    title: title || '新会话',
    createdAt: now,
    updatedAt: now,
    messageCount: 0,
  };
  
  sessionStorage.saveSession(session);
  return session;
}

/**
 * Get all sessions
 */
export function getAllSessions(): ChatSession[] {
  return sessionStorage.getAllSessions();
}

/**
 * Get a session by ID
 */
export function getSession(sessionId: string): ChatSession | undefined {
  const sessions = sessionStorage.getAllSessions();
  return sessions.find((s) => s.id === sessionId);
}

/**
 * Update a session
 */
export function updateSession(session: ChatSession): void {
  sessionStorage.saveSession(session);
}

/**
 * Delete a session
 */
export function deleteSession(sessionId: string): void {
  sessionStorage.deleteSession(sessionId);
}

/**
 * Get messages for a session
 */
export function getSessionMessages(sessionId: string): Message[] {
  return sessionStorage.getSessionMessages(sessionId);
}

/**
 * Add a message to a session
 */
export function addMessage(message: Message): void {
  sessionStorage.saveMessage(message);
}

/**
 * Add multiple messages to a session
 */
export function addMessages(sessionId: string, messages: Message[]): void {
  sessionStorage.saveMessages(sessionId, messages);
}

/**
 * Generate session title from first user message
 */
export function generateSessionTitle(firstMessage: string): string {
  // Use first 30 characters of the message as title
  const title = firstMessage.trim().substring(0, 30);
  return title || '新会话';
}

/**
 * Update session title
 */
export function updateSessionTitle(sessionId: string, title: string): void {
  const session = getSession(sessionId);
  if (session) {
    session.title = title;
    sessionStorage.saveSession(session);
  }
}

/**
 * Export session messages to Markdown file
 */
export function exportSessionToMarkdown(sessionId: string): void {
  const session = getSession(sessionId);
  if (!session) {
    throw new Error('会话不存在');
  }

  const messages = getSessionMessages(sessionId);
  if (messages.length === 0) {
    throw new Error('会话中没有消息');
  }

  // Get user and agent names from settings
  const userName = settingsService.getUserName();
  const agentName = settingsService.getAgentName();
  
  // Format messages as Markdown
  let markdown = `# ${session.title}\n\n`;
  markdown += `**创建时间**: ${new Date(session.createdAt).toLocaleString('zh-CN')}\n`;
  markdown += `**更新时间**: ${new Date(session.updatedAt).toLocaleString('zh-CN')}\n`;
  markdown += `**消息数量**: ${messages.length}\n\n`;
  markdown += `---\n\n`;

  // Add messages
  messages.forEach((message, index) => {
    const timestamp = new Date(message.timestamp).toLocaleString('zh-CN');
    const roleName = message.role === 'user' ? userName : agentName;
    
    markdown += `## ${index + 1}. ${roleName}\n\n`;
    markdown += `**时间**: ${timestamp}\n\n`;
    markdown += `${message.content}\n\n`;
    markdown += `---\n\n`;
  });

  // Create blob and download
  const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  
  // Sanitize filename (remove invalid characters)
  const sanitizedTitle = session.title.replace(/[<>:"/\\|?*]/g, '_');
  link.download = `${sanitizedTitle}_${new Date().toISOString().split('T')[0]}.md`;
  
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

