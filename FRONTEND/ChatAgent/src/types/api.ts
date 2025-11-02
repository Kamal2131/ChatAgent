export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
  id?: string;
}

export interface ChatRequest {
  user_id: string;
  message: string;
}

export interface ChatResponse {
  response: string;
  status?: 'success' | 'error';
  timestamp?: string;
}

export interface SessionResponse {
  message: string;
  status: 'success' | 'error';
}