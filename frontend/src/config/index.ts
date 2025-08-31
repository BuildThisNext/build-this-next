// Configuration for the application
export const config = {
  // API Configuration
  api: {
    baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
    endpoints: {
      problemSpaces: '/api/v1/projects/problem-spaces',
    },
  },
  // App Configuration
  app: {
    name: 'Build This Next',
    version: '1.0.0',
  },
  // Default values
  defaults: {
    pagination: {
      limit: 6,
    },
  },
} as const;

// Type-safe configuration access
export type Config = typeof config;
