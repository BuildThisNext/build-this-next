# Backend

## Run

From `backend/`: `poetry install`, then `poetry run python app/main.py` (serves on :8000). Settings load from `backend/.env` through `app/core/config.py`. Nearly every field there is required, with no default, so the app won't start until all the provider keys are set.

The news scheduler starts with the FastAPI lifespan (`app/api/server.py`), so a running server pulls Articles and runs the Agent pipeline on a timer, spending LLM and embedding calls.

## Test

From `backend/`: `poetry run pytest` and `poetry run ruff check <changed files>`. Ruff applies only to new and changed files; the legacy code isn't clean yet, so it isn't mass-fixed.

Tests go in `backend/tests/`, mirroring `app/`. Build entities with `tests/builders.py`. Async tests use `@pytest.mark.anyio`. Test through a module's interface: domain and application logic with in-memory fakes at the repository and embedding seams, never live Firestore or LLM calls.

## Layout

Clean architecture, with dependencies pointing inward:

- `app/api`: FastAPI routers (`v1/endpoints`), request/response schemas (`v1/schemas`), and DI glue (`dependencies.py`).
- `app/application`: use cases (one per operation) and services that compose them.
- `app/domain`: entities (Pydantic) and repository ports (abstract classes).
- `app/infrastructure`: adapters for Firestore, the LLM providers, embeddings, the news feed gateway, the agents and the Agent pipeline, and the scheduler.
- `app/core/container.py`: builds and wires every adapter. `agent_config.py` holds per-Stage prompts and model settings.

Problem Space matching lives in `domain/services/problem_space_matching.py` (pure rules) behind `MatchProblemSpacesUseCase`. Known drift from the layering, on the list to fix: some use cases and `ProjectService` still import API schemas or concrete infrastructure classes.

Firestore collections: `raw-news` (Articles), `pipeline-runs`, `problem-spaces`, `claimed`, `feedback`.
