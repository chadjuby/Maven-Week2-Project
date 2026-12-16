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

## Milestone 2: graph store

**Built**
- `uv add pyyaml networkx`. This also fixes `corpus/verify.py`, which imported both and failed before. `uv run python corpus/verify.py corpus` now passes (67 nodes, 129 edges, g1 to g4 expected answers print).
- `rag/graph_store.py`: `load_graph` (MultiDiGraph, relation as edge key), `entity_catalog` / `catalog_nodes` (46 non-document nodes), `filter_catalog_ids`, `match_entities` (whole-word, case-insensitive name and alias fallback), `expand` (2 hops, both directions, never enters Document nodes, 150-edge cap keeping closest edges first), `source_documents`, `serialize` (edge lines, `Name: key=value` property lines, `Sources:` line) and `counts`.
- `tests/test_graph_store.py`: 16 tests covering the SPEC section 12 graph items. 24 tests pass in total, none call a model.

**What went wrong**
- One test expected ADR-012 to be described only by its own file. The architecture review note also DESCRIBES it (org.yaml line 251), so the code was right and the test was wrong. Fixed the test.

**What changed**
- Hop rule: nodes are found by breadth-first search to 2 hops. Edges are the ones between found nodes, ranked by `min(distance of ends) + 1`. So an edge between two 2-hop nodes ranks 3 and is dropped first when over the cap. Within a rank, order is by source, relation, target, so results are deterministic.
- Seeds that are Document ids are dropped, matching the catalog.
- Subgraph sizes for sample seeds: inc_0314 gives 36 edges, proj_soc2_2026 gives 45, team_payments plus Kafka gives 67. All are under the cap, so the cap rarely bites on this dataset.

**Check by hand**
- Run `uv run python corpus/verify.py corpus` and `uv run pytest`.
- Skim the serialized output for `inc_0314` (print `gs.serialize(g, gs.expand(g, ["inc_0314"]))`) and confirm the lines read well for an LLM.
- Edge properties are written as `[key=value]` after the edge. SPEC section 8 shows no properties on its sample line, so this is my addition. Say if you want a different form.
