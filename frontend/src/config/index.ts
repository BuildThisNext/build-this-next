export const config = {
  api: {
    baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
    timeout: 60000, // 60 seconds timeout for AI processing
    endpoints: {
      problemSpaces: '/api/projects/problem-spaces',
      claimProblemSpace: '/api/projects/problem-spaces/claim',
      userSubmission: '/api/user-submissions/submit',
      feedback: '/api/feedback',
    },
  },
  app: {
    name: 'Build This Next',
    version: '1.0.0',
  },
  defaults: {
    pagination: {
      page: 1,
      limit: 6,
    },
  },
} as const;

export type Config = typeof config;
