# Repository Guidelines

## Project Structure & Module Organization
- Root entrypoint the FastAPI app via `main.py`; HTTP layer lives under `api/` with versioned routers (`api/v1/`).
- Cross-cutting concerns such as configuration and authentication sit in `core/`, while Firestore access is abstracted by `db/firebase_client.py`.
- Domain models (`models/`) and services (`services/`) isolate validation, baseline analytics, and event orchestration. Add new features here before wiring routes.
- Virtual environment files reside in `venv/`; keep dependencies in `requirements.txt` and avoid checking additional env artifacts.

## Build, Test, and Development Commands
- `python -m venv .venv && source .venv/bin/activate` – create/activate a local environment before installing dependencies.
- `pip install -r requirements.txt` – install runtime and tooling packages.
- `uvicorn main:app --reload --port 8000` – run the API locally with hot reload.
- `pytest` – execute the test suite once tests are added; prefer targeted runs (`pytest services/test_event_service.py`).

## Coding Style & Naming Conventions
- Use Python 3.11+ type hints and keep modules formatted with PEP 8 spacing (4-space indents). Auto-format using `ruff format` if available, and lint with `ruff check` to catch import/order issues.
- Name async coroutines with verbs (`ingest_health_metrics`), services with `Service` suffix, and Pydantic models with `Model`/`Request`/`Response` suffixes for clarity.
- Group configuration in `Settings` subclasses and expose dependency hooks via `get_*` factory functions.

## Testing Guidelines
- Target unit tests around services and database adapters; mock Firestore via fixtures to keep runs deterministic.
- Name test files `test_<module>.py` and structure with `describe/it`-style function names for readability.
- Ensure new features include positive, negative, and authentication coverage; keep coverage notes in PRs until an automated report is available.

## Commit & Pull Request Guidelines
- Write commits in the imperative mood (`Add Firestore query helper`) and keep them focused on a single concern.
- Pull requests should summarize the change, list validation steps (e.g. `pytest`, manual endpoint checks), and reference related issues.
- Include screenshots or curl snippets when altering API responses, and call out migrations or config changes in bold for reviewers.

## Security & Configuration Tips
- Store Firebase credentials outside the repo and reference them via `Settings.firebase_credentials_file`; verify paths with `core.config.resolve_credentials_path`.
- Never log raw tokens; rely on the existing structured logging and only add contextual metadata (event IDs, user IDs).
