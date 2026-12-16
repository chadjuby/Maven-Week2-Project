# Build log

Claude Code appends one entry per milestone (see CLAUDE.md).

## Milestone 1: uv project, config, empty Streamlit page

**Built**
- `pyproject.toml`, `uv.lock`, `.python-version` (Python 3.12). Dependencies: `python-dotenv`, `streamlit`; dev: `pytest`. Other packages arrive in the milestones that use them.
- `rag/config.py`: `Settings` dataclass and `load_settings()`. Reads `.env`, with real environment variables overriding. Raises `ConfigError` naming missing variables (never values). Enforces `LLM_BASE_URL` ends in `/v1` and `EMBED_BASE_URL` does not. API key is excluded from `repr` and shown only as "set"/"not set".
- `app.py`: placeholder page; sidebar shows model names, endpoints and key status, or the config error as a readable message.
- `tests/test_config.py`: 8 tests, no network.

**What went wrong**
- `uv init` wrote `requires-python = ">=3.13"`, which conflicted with the spec's 3.12. Changed to `>=3.12,<3.13`.
- pytest could not import `rag` because the project has no build backend. Added `pythonpath = ["."]` under `[tool.pytest.ini_options]`.

**What changed**
- SPEC.md section 11: the tree root `org-knowledge-rag/` became `(repo root)/`, since this repo is the root.
- README.md left for milestone 8, as in the build order.

**Check by hand**
- `cp .env.example .env`, fill in real values, then `uv run streamlit run app.py`. The sidebar should show your models and endpoints, and the key as "set".
- Streamlit suggests installing `watchdog` for faster reloads; optional, not added.
