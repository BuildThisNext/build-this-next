# Build This Next

Monorepo: `backend/` (Python 3.11, FastAPI, Firestore, LangChain) and `frontend/` (React + Vite + TS). Each has its own CLAUDE.md.

Domain language lives in `GLOSSARY.md`. Use its terms (Article, Problem Space, Developer Profile, Claim…) in code, commits and conversation. When a term is resolved or sharpened, update the glossary in the same change. Architecture decisions live in `docs/adr/` (created when the first one is written). Treat them as settled.

## Branches and commits

- `dev` is the integration branch. Branch features off `dev` as `feat/<slug>` or `fix/<slug>` and merge back into it.
- Releases are cut from `dev` to `release/vX.Y.Z` and tagged `vX.Y.Z`. Bump the version in `backend/pyproject.toml` and `frontend/package.json` together.
- `main` trails behind; it is updated only by merging a release on GitHub.
- `archive/*` tags preserve abandoned branches. They are history only.
- Commits use Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `chore:`).
- Secrets live in `.env` files and key files, which are gitignored. They stay out of commits.

## Gotchas

- `.gitignore` lists `__init__.py`, so new Python package markers are silently untracked. Add them with `git add -f`.
- There are no automated tests yet. New or changed backend behaviour comes with pytest tests (see `backend/CLAUDE.md`).
