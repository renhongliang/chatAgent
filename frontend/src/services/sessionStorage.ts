/** LocalStorage session storage service */

import { ChatSession } from '../models/ChatSession';
import { Message } from '../models/Message';

const SESSIONS_KEY = 'chat_sessions';
const MESSAGES_KEY_PREFIX = 'chat_messages_';

/**
 * Get all sessions from localStorage
 */
export function getAllSessions(): ChatSession[] {
  try {
    const data = localStorage.getItem(SESSIONS_KEY);
    if (!data) {
      return [];
    }
    return JSON.parse(data) as ChatSession[];
  } catch (error) {
    console.error('Error loading sessions from localStorage:', error);
    return [];
  }
}

/**
 * Save a session to localStorage
 */
export function saveSession(session: ChatSession): void {
  try {
    const sessions = getAllSessions();
    const index = sessions.findIndex((s) => s.id === session.id);
    
    if (index >= 0) {
      sessions[index] = session;
    } else {
      sessions.push(session);
    }
    
    // Sort by updatedAt descending
    sessions.sort((a, b) => 
      new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime()
    );
    
    localStorage.setItem(SESSIONS_KEY, JSON.stringify(sessions));
  } catch (error) {
    console.error('Error saving session to localStorage:', error);
  }
}

/**
 * Delete a session from localStorage
 */
export function deleteSession(sessionId: string): void {
  try {
    const sessions = getAllSessions();
    const filtered = sessions.filter((s) => s.id !== sessionId);
    localStorage.setItem(SESSIONS_KEY, JSON.stringify(filtered));
    
    // Also delete messages for this session
    localStorage.removeItem(`${MESSAGES_KEY_PREFIX}${sessionId}`);
  } catch (error) {
    console.error('Error deleting session from localStorage:', error);
  }
}

/**
 * Get messages for a session
 */
export function getSessionMessages(sessionId: string): Message[] {
  try {
    const data = localStorage.getItem(`${MESSAGES_KEY_PREFIX}${sessionId}`);
    if (!data) {
      return [];
    }
    return JSON.parse(data) as Message[];
  } catch (error) {
    console.error('Error loading messages from localStorage:', error);
    return [];
  }
}

/**
 * Save a message to a session
 */
export function saveMessage(message: Message): void {
  try {
    const messages = getSessionMessages(message.sessionId);
    const index = messages.findIndex((m) => m.id === message.id);
    
    if (index >= 0) {
      messages[index] = message;
    } else {
      messages.push(message);
    }
    
    // Sort by timestamp ascending
    messages.sort((a, b) => 
      new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime()
    );
    
    localStorage.setItem(
      `${MESSAGES_KEY_PREFIX}${message.sessionId}`,
      JSON.stringify(messages)
    );
    
    // Update session's last message and updatedAt
    const sessions = getAllSessions();
    const session = sessions.find((s) => s.id === message.sessionId);
    if (session) {
      session.lastMessage = message.content.substring(0, 100);
      session.lastMessageAt = message.timestamp;
      session.updatedAt = message.timestamp;
      session.messageCount = messages.length;
      saveSession(session);
    }
  } catch (error) {
    console.error('Error saving message to localStorage:', error);
  }
}

/**
 * Save multiple messages to a session
 */
export function saveMessages(sessionId: string, messages: Message[]): void {
  try {
    localStorage.setItem(
      `${MESSAGES_KEY_PREFIX}${sessionId}`,
      JSON.stringify(messages)
    );
    
    // Update session
    const sessions = getAllSessions();
    const session = sessions.find((s) => s.id === sessionId);
    if (session) {
      const lastMessage = messages[messages.length - 1];
      if (lastMessage) {
        session.lastMessage = lastMessage.content.substring(0, 100);
        session.lastMessageAt = lastMessage.timestamp;
        session.updatedAt = lastMessage.timestamp;
      }
      session.messageCount = messages.length;
      saveSession(session);
    }
  } catch (error) {
    console.error('Error saving messages to localStorage:', error);
  }
}

