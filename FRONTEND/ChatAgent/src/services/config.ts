// Environment-based configuration
const getApiBaseUrl = (): string => {
  // Check if we're in development, staging, or production
  const env = import.meta.env.MODE || 'development';
  
  switch (env) {
    case 'production':
      return import.meta.env.VITE_API_BASE_URL || 'https://api.yourdomain.com/api/v1';
    case 'staging':
      return import.meta.env.VITE_API_BASE_URL || 'https://staging-api.yourdomain.com/api/v1';
    default:
      return import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api/v1';
  }
};

export const API_CONFIG = {
  BASE_URL: getApiBaseUrl(),
  TIMEOUT: parseInt(import.meta.env.VITE_API_TIMEOUT || '30000'),
  RETRY_ATTEMPTS: parseInt(import.meta.env.VITE_API_RETRY_ATTEMPTS || '3'),
  HEADERS: {
    'Content-Type': 'application/json',
  },
} as const;

// Feature flags
export const FEATURES = {
  ENABLE_RETRY: import.meta.env.VITE_ENABLE_RETRY !== 'false',
  ENABLE_TYPING_INDICATOR: import.meta.env.VITE_ENABLE_TYPING_INDICATOR !== 'false',
  ENABLE_MESSAGE_TIMESTAMPS: import.meta.env.VITE_ENABLE_MESSAGE_TIMESTAMPS !== 'false',
  MAX_MESSAGE_HISTORY: parseInt(import.meta.env.VITE_MAX_MESSAGE_HISTORY || '100'),
} as const;