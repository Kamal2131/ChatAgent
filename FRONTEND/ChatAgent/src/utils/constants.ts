// Application Constants
export const APP_CONFIG = {
  NAME: 'AI Agent Assistant',
  VERSION: '1.0.0',
  DESCRIPTION: 'Powered by GPT-4',
} as const;

// Chat Configuration
export const CHAT_CONFIG = {
  MAX_MESSAGE_LENGTH: 4000,
  TYPING_DELAY: 100,
  AUTO_SCROLL_DELAY: 100,
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY: 1000,
} as const;

// UI Constants
export const UI_CONSTANTS = {
  MESSAGES_HEIGHT: '500px',
  MAX_MESSAGES_DISPLAY: 100,
  ANIMATION_DURATION: 300,
} as const;

// Quick Actions
export const QUICK_ACTIONS = [
  { label: 'Create identifier', value: 'create_identifier' },
  { label: 'View states', value: 'view_states' },
  { label: 'Help', value: 'help' },
] as const;

// Error Messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'Network connection failed. Please check your internet connection.',
  SERVER_ERROR: 'Server is temporarily unavailable. Please try again later.',
  TIMEOUT_ERROR: 'Request timed out. Please try again.',
  VALIDATION_ERROR: 'Please enter a valid message.',
  UNKNOWN_ERROR: 'An unexpected error occurred. Please try again.',
} as const;