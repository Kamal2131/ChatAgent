import type { ChatRequest, ChatResponse, SessionResponse } from '../types/api';

// API Configuration
const API_CONFIG = {
  BASE_URL: 'http://localhost:8001/api/v1',
  TIMEOUT: 30000,
  HEADERS: {
    'Content-Type': 'application/json',
  },
};

// Custom API Error Class
export class ApiException extends Error {
  constructor(
    message: string,
    public status?: number,
    public code?: string
  ) {
    super(message);
    this.name = 'ApiException';
  }
}

// HTTP Client with error handling
class HttpClient {
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_CONFIG.BASE_URL}${endpoint}`;
    
    const config: RequestInit = {
      ...options,
      headers: {
        ...API_CONFIG.HEADERS,
        ...options.headers,
      },
    };

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);
      
      const response = await fetch(url, {
        ...config,
        signal: controller.signal,
      });
      
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new ApiException(
          `HTTP Error: ${response.statusText}`,
          response.status
        );
      }

      return await response.json();
    } catch (error) {
      if (error instanceof ApiException) {
        throw error;
      }
      
      if (error instanceof Error) {
        if (error.name === 'AbortError') {
          throw new ApiException('Request timeout', 408);
        }
        throw new ApiException(`Network Error: ${error.message}`);
      }
      
      throw new ApiException('Unknown error occurred');
    }
  }

  async get<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'GET' });
  }

  async post<T>(endpoint: string, data?: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: 'DELETE' });
  }
}

// Create HTTP client instance
const httpClient = new HttpClient();

// API Service Functions
export const chatApi = {
  // Send chat message
  sendMessage: async (request: ChatRequest): Promise<ChatResponse> => {
    return httpClient.post<ChatResponse>('/agent/chat', request);
  },

  // Clear chat session
  clearSession: async (userId: string): Promise<SessionResponse> => {
    return httpClient.delete<SessionResponse>(`/agent/session/${userId}`);
  },

  // Health check
  healthCheck: async (): Promise<{ status: string }> => {
    return httpClient.get<{ status: string }>('/health');
  },
};

// Export for easy access
export default chatApi;