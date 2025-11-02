import { useState, useCallback, useRef } from 'react';
import type { ChatMessage } from '../types/api';
import { chatApi, ApiException } from '../services/api';

interface UseChatReturn {
  messages: ChatMessage[];
  loading: boolean;
  sendMessage: (message: string) => Promise<void>;
  clearChat: () => Promise<void>;
}

export const useChat = (userId: string): UseChatReturn => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = useCallback(async (message: string) => {
    if (!message.trim() || loading) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
      id: Date.now().toString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await chatApi.sendMessage({
        user_id: userId,
        message: message,
      });

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: response.timestamp || new Date().toISOString(),
        id: (Date.now() + 1).toString(),
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      let errorMessage = 'Failed to send message. Please try again.';
      
      if (err instanceof ApiException) {
        switch (err.status) {
          case 408:
            errorMessage = 'Request timeout. Please check your connection.';
            break;
          case 500:
            errorMessage = 'Server error. Please try again later.';
            break;
          case 429:
            errorMessage = 'Too many requests. Please wait a moment.';
            break;
          default:
            errorMessage = err.message;
        }
      }

      const errorMsg: ChatMessage = {
        role: 'assistant',
        content: `❌ ${errorMessage}`,
        timestamp: new Date().toISOString(),
        id: (Date.now() + 1).toString(),
      };
      
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  }, [userId, loading]);

  const clearChat = useCallback(async () => {
    try {
      await chatApi.clearSession(userId);
      setMessages([]);
    } catch (err) {
      console.error('Failed to clear session:', err);
      setMessages([]);
    }
  }, [userId]);

  return {
    messages,
    loading,
    sendMessage,
    clearChat,
  };
};