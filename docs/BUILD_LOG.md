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

## Milestone 3: vector ingest and hybrid retrieval

**Built**
- Dependencies: `langchain-core`, `langchain-text-splitters`, `langchain-community`, `langchain-chroma`, `langchain-ollama`, `langchain-classic`, `rank_bm25`.
- `rag/ingest.py`: loads the 21 documents, splits on `#`/`##` headings, then to at most 2000 characters with 200 overlap. Each chunk keeps `source`, `section` and `title`. Rebuilds Chroma from scratch, writes `data/chunks.json` and `data/index_meta.json` (embedding model name, document and chunk counts), and prints vector and graph counts. Embedding failures become a readable `IngestError`, and a failed run leaves no partial index.
- `rag/retrieval.py`: `PrefixedEmbeddings` (`search_document: ` / `search_query: ` on embedding input only), `check_index` (blocks on a missing index or a different embedding model), and `build_hybrid_retriever` (BM25 + Chroma, 0.5 / 0.5, top 5).
- `tests/fakes.py`, `tests/test_ingest.py`, `tests/test_retrieval.py`: 13 new tests, 37 in total, all with fake embeddings.
- Live run: `uv run python -m rag.ingest` gave 21 documents, 94 chunks, 67 nodes, 129 edges in about 6 seconds.

**What went wrong**
- `EnsembleRetriever` returns up to 10 merged results (5 from each side), not 5. Added a small `HybridRetriever` wrapper that truncates to the top 5.
- `BM25Retriever` comes from `langchain-community`, which prints a sunset deprecation warning on import. It works; replacing it is a later cleanup, not needed now.

**What changed**
- SPEC section 11: added `rag/retrieval.py` to the layout. Keeping the retrieval code out of `ingest.py` lets the app import it without pulling in the ingest CLI.
- Token limits are approximated as characters (about 4 per token) to avoid tiktoken's network download. At 84 to 200 words per document, the cap almost never triggers: 94 chunks come from 21 documents.

**Check by hand**
- Live retrieval for the ADR-012 "why" question ranks `adr_012...#Decision` first. An out-of-scope question (stock price) still returns 5 unrelated passages. That is expected: refusing is the relevance check's job in milestone 4.
- `data/` is git-ignored, so the index is not committed.

## Milestone 4: both LangGraph flows and prompts

**Built**
- `uv add langgraph langchain-openai`.
- `rag/prompts.py`: every prompt and both refusal texts (vector: "I couldn't find this in the documents."; graph: "I couldn't find this in the knowledge graph.").
- `rag/llm.py`: `make_chat_model` (temperature 0, timeout 120 s), `call_llm`, `is_yes`, `split_citations`, `FlowError`.
- `rag/vector_flow.py`: `VectorFlow(llm, retriever).run(question)`: retrieve, check_relevance, generate or refuse.
- `rag/graph_flow.py`: `GraphFlow(llm, graph).run(question)`: link_entities, expand, check_relevance, generate or refuse. Entity linking drops ids not in the catalog, falls back to name and alias matching, and refuses when nothing links.
- Both `run()` calls return the same dict: `answer`, `refused`, `citations`, `unverified_citations`, `retrieved`, `trace`, `latency`. Milestones 5 and 6 read it.
- Tests: `tests/fakes.py` (scripted `FakeLLM`, `FakeRetriever`), `test_vector_flow.py`, `test_graph_flow.py`, `test_prompts.py`. 75 tests pass, none call a model.

**What went wrong**
- My test that keeps prompts out of flow modules flagged a docstring as a prompt. It now skips docstrings.

**What changed**
- SPEC section 11: added `rag/llm.py` to the layout.
- Citations are checked against what was retrieved. Ones that match go in `citations`; invented ones go in `unverified_citations`, so the UI and eval can show them rather than trust them. For graph answers, document file names from the `Sources:` line count as valid citations as well as node names.
- Relevance parsing is strict: only a reply that is exactly `yes` (ignoring case and punctuation) passes. "Yes, but..." refuses. Watch for false refusals in the first eval run.

**Live check (Strata + Ollama)**
- g1, graph: correct. It linked the March 2026 payout delay, found Kafka, and named Employer File Ingestion v2 and Reimbursement Approval Automation, with valid citations. 3.1 s.
- g1, vector: refused, 2.4 s. Hybrid retrieval returned none of the Kafka passages (none of the 5 chunks mention Kafka, and the incident review was not retrieved), and the relevance check correctly said `no`. This is the multi-hop weakness the project measures. I did not tune anything for it.
- "What is Copperline's stock price?": both systems refused, in 0.4 s each. The graph flow linked no entities and stopped before any relevance call.

**Check by hand**
- Read the graph answer for g1. It also added a "for context" remark after the facts; check it stays grounded in the listed facts.
- Try a few questions of your own once milestone 5 gives you the UI.

## Milestone 5: Streamlit page with side-by-side answers and the Graph tab

**Built**
- `uv add plotly`.
- `app.py`: question box, Vector / Graph / Both radio (default Both), Ask button (Enter submits). Answers and Graph in two tabs. Each answer shows its text, verified citations, a note for citations not found in what was retrieved, the time taken, and a "What was retrieved" expander (passages for vector; linked entities, how they were linked and the serialized subgraph for graph). Refusals show as a warning with a short note. Sidebar: document, chunk, node and edge counts, chat and embedding model names, and a Rebuild button. Results live in `st.session_state`, so switching tabs does not re-run the models.
- `rag/runtime.py`: `build_systems`, `run_systems` (Both mode runs the two flows in parallel threads; one failing does not hide the other), `readable_error`, `rebuild_index`.
- `rag/viz.py`: Plotly figure with a seeded spring layout, nodes colored by type (Okabe-Ito colorblind-safe palette), linked entities drawn larger with a dark outline, and the relation and direction on hover.
- `tests/test_viz.py`, `tests/test_runtime.py`, `tests/test_app.py` (Streamlit `AppTest` with fakes). 94 tests pass, none call a model.

**What went wrong**
- Two test bugs: `AppTest.from_file("app.py")` resolves relative to the test file, so the tests now use an absolute path; and a 2-hop subgraph of `inc_0314` contains other incidents, so my size assertion now checks the named node.
- Streamlit renders `$...$` as LaTeX, which would mangle dollar amounts such as "$5,000" in answers. Answers are escaped before display, with a test.

**What changed**
- SPEC section 11: added `rag/runtime.py` and `rag/viz.py` to the layout.
- Plotly chosen over pyvis (your decision). Nodes can't be dragged; hovering shows each relationship.
- I took your "Use Plotly" as a go-ahead on the plan's other defaults (two new modules, parallel Both mode, live check). Say if you wanted to be asked first.

**Live check (real endpoints, via AppTest)**
- g1, Both mode: two columns. Vector refused (1.7 s); GraphRAG answered (5.5 s). The Graph tab drew a 19-node, 36-edge subgraph. No exceptions or error messages.
- Stock price, Both mode: both refused (0.7 s each); the Graph tab drew nothing and said no entities were linked.
- `streamlit run app.py` starts headless and serves HTTP 200 with no traceback in the log.

**Check by hand (I cannot see a browser)**
- Run `uv run streamlit run app.py`, ask g1 in Both mode, and open the Graph tab. Check that the labels are readable, the colors are distinguishable, and the linked entity stands out.
- Labels on all nodes may crowd on larger subgraphs (2-hop around a person or team can reach 25+ nodes). If so, show labels only on hover or only for linked nodes.
- Try the Rebuild button once. It calls your Ollama server and takes a few seconds; I did not click it during testing.
