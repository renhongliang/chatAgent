/** Chat interface component */

import React, { useState, useEffect } from 'react';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { ErrorDisplay } from './ErrorDisplay';
import { sendChatMessage, sendChatMessageStream } from '../services/chatApi';
import { Message } from '../models/Message';
import * as sessionService from '../services/sessionService';
import * as settingsService from '../services/settingsService';

interface ChatInterfaceProps {
  sessionId: string;
  onMessageSent?: (message: Message) => void;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  sessionId,
  onMessageSent,
}) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [streaming, setStreaming] = useState(true);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load messages when session changes
  useEffect(() => {
    if (sessionId) {
      const sessionMessages = sessionService.getSessionMessages(sessionId);
      // Convert to Message format (with Date timestamps for display)
      setMessages(
        sessionMessages.map((msg) => ({
          ...msg,
          timestamp: new Date(msg.timestamp),
        }))
      );
    } else {
      setMessages([]);
    }
  }, [sessionId]);

  const handleSendMessage = async (content: string) => {
    if (!content.trim() || isLoading || !sessionId) return;

    const now = new Date().toISOString();

    // Add user message
    const userMessage: Message = {
      id: crypto.randomUUID(),
      sessionId,
      role: 'user',
      content,
      timestamp: now,
    };
    
    // Save to localStorage
    sessionService.addMessage(userMessage);
    
    // Update local state
    setMessages((prev) => [...prev, { ...userMessage, timestamp: new Date(now) }]);
    setIsLoading(true);
    setError(null);

    if (onMessageSent) {
      onMessageSent(userMessage);
    }

    // Generate session title from first user message if needed
    const session = sessionService.getSession(sessionId);
    if (session && session.messageCount === 0) {
      const title = sessionService.generateSessionTitle(content);
      sessionService.updateSessionTitle(sessionId, title);
    }

    // Prepare chat history (all messages before the current user message)
    const historyMessages = messages.map((msg) => ({
      role: msg.role,
      content: msg.content,
    }));

    try {
      if (streaming) {
        // Streaming mode
        const assistantMessageId = crypto.randomUUID();
        let assistantMessageContent = '';
        const assistantMessageTimestamp = new Date().toISOString();

        // Add placeholder assistant message
        const placeholderMessage: Message = {
          id: assistantMessageId,
          sessionId,
          role: 'assistant',
          content: '',
          timestamp: assistantMessageTimestamp,
        };
        setMessages((prev) => [...prev, { ...placeholderMessage, timestamp: new Date(assistantMessageTimestamp) }]);

        // Get active knowledge bases from settings
        const activeKbIds = settingsService.getActiveKnowledgeBases();

        sendChatMessageStream(
          {
            message: content,
            session_id: sessionId,
            streaming: true,
            knowledge_base_ids: activeKbIds.length > 0 ? activeKbIds : undefined,
            history: historyMessages,
          },
          (chunk) => {
            assistantMessageContent += chunk.chunk;
            setMessages((prev) => {
              const updated = [...prev];
              const lastMsg = updated[updated.length - 1];
              if (lastMsg?.role === 'assistant' && lastMsg.id === assistantMessageId) {
                lastMsg.content = assistantMessageContent;
                return updated;
              }
              return prev;
            });
          },
          (err) => {
            setError(err.message);
            setIsLoading(false);
          },
          () => {
            // Save final message to localStorage
            const finalMessage: Message = {
              id: assistantMessageId,
              sessionId,
              role: 'assistant',
              content: assistantMessageContent,
              timestamp: assistantMessageTimestamp,
            };
            sessionService.addMessage(finalMessage);
            setIsLoading(false);
            if (onMessageSent) {
              onMessageSent(finalMessage);
            }
          }
        );
      } else {
        // Non-streaming mode
        // Get active knowledge bases from settings
        const activeKbIds = settingsService.getActiveKnowledgeBases();
        // Prepare chat history (current messages before adding assistant response)
        const historyMessages = messages.map((msg) => ({
          role: msg.role,
          content: msg.content,
        }));

        const response = await sendChatMessage({
          message: content,
          session_id: sessionId,
          streaming: false,
          knowledge_base_ids: activeKbIds.length > 0 ? activeKbIds : undefined,
          history: historyMessages,
        });

        const assistantMessage: Message = {
          id: response.message_id,
          sessionId,
          role: 'assistant',
          content: response.content,
          timestamp: response.timestamp || new Date().toISOString(),
          sources: response.sources,
        };

        // Save to localStorage
        sessionService.addMessage(assistantMessage);

        // Update local state
        setMessages((prev) => [...prev, { ...assistantMessage, timestamp: new Date(assistantMessage.timestamp) }]);
        setIsLoading(false);

        if (onMessageSent) {
          onMessageSent(assistantMessage);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : '发送消息失败');
      setIsLoading(false);
    }
  };

  const handleRetry = () => {
    if (messages.length > 0) {
      const lastUserMessage = [...messages].reverse().find((m) => m.role === 'user');
      if (lastUserMessage) {
        handleSendMessage(lastUserMessage.content);
      }
    }
  };

  const handleExport = () => {
    try {
      sessionService.exportSessionToMarkdown(sessionId);
    } catch (err) {
      setError(err instanceof Error ? err.message : '导出失败');
    }
  };

  const productName = settingsService.getProductName();

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>{productName}</h2>
        <div className="chat-header-actions">
          <button
            className="chat-export-btn"
            onClick={handleExport}
            title="导出会话"
            disabled={messages.length === 0}
          >
            📥 导出
          </button>
          <label>
            <input
              type="checkbox"
              checked={streaming}
              onChange={(e) => setStreaming(e.target.checked)}
            />
            流式响应
          </label>
        </div>
      </div>

      {error && <ErrorDisplay message={error} onRetry={handleRetry} />}

      <MessageList 
        messages={messages.map(m => ({
          id: m.id,
          role: m.role,
          content: m.content,
          timestamp: m.timestamp instanceof Date ? m.timestamp : new Date(m.timestamp),
        }))} 
        isLoading={isLoading} 
      />

      <MessageInput onSend={handleSendMessage} disabled={isLoading} />
    </div>
  );
};

