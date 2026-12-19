# Frontend

React + Vite + TypeScript. The scripts are in `package.json`. Run `npm run build` (type-check plus bundle) and `npm run lint` before committing.

- `src/services/api.ts` is the only module that talks to the backend. The base URL and paths come from `src/config/index.ts`.
- `src/types/api.ts` mirrors the backend's `app/api/v1/schemas` by hand. When a backend schema changes, update it in the same change.
- Components are in `src/components`, with one stylesheet per component in `src/styles`. Stateful form logic lives in `src/hooks`.
