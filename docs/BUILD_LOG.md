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

## Milestone 6: evaluation script and first run (v1)

**Built**
- `eval/run_eval.py` (`uv run python -m eval.run_eval [--label v1] [--report-only]`): runs the 10 questions through both flows one at a time, scores them, and writes `eval/results.csv` and `eval/results.md`. `--label v1` also saves `results_v1.csv` and `results_v1.md`. `--report-only` rebuilds `results.md` from `results.csv` including hand-filled `manual_correct` and `manual_faithful` columns, with no model calls.
- Measures: key-fact recall (case-insensitive), correct (recall 100%, or manual override), faithful (LLM judge, or manual override), refused, retrieval hit, latency. The summary gives accuracy, faithfulness, retrieval hit rate, refusals, and median and maximum latency per system and group, then the winner per question against `expected_winner`.
- Judge prompt added to `rag/prompts.py`. Judge replies that cannot be parsed count as unfaithful.
- `eval/questions.yaml`: added `expected_sources` to every question (see below).
- `tests/test_eval.py`: 20 tests, no live models. 114 tests pass in total.

**Rules decided with you**
- `expected_sources` rule: documents that state the edges between the answer's nodes (from `org.yaml`); if there are none, documents that contain every key fact. Derived from the corpus, not from retrieval output. You reviewed the table and narrowed b3 to `incident_2026_05_02_file_rejection.md` and v3 to `project_employer_file_ingestion_v2.md`.
- Winner: correct beats incorrect; if both are incorrect, higher recall wins; equal gives `tie` (both correct) or `neither`.
- Faithfulness counts answered questions only (refusals have no claims). The judge is the same chat model that wrote the answers, so it may be lenient; no second judge, as agreed. The graph retrieval hit ignores key facts that are not nodes, and is `n/a` when none are.

**First run (v1, no tuning)** (`Strata-Qwen4` + `nomic-embed-text`, 61 s in total)

| | Accuracy | Faithfulness | Retrieval hit | Refusals | Median s | Max s |
|---|---|---|---|---|---|---|
| Vector | 30% (3/10) | 100% (5/5) | 70% (7/10) | 5 | 1.8 | 2.9 |
| Graph | 60% (6/10) | 100% (7/7) | 88% (7/8) | 3 | 2.8 | 4.0 |

Expected winner matched on 4 of 10 questions.

| Q | Vector | Graph | Winner | Expected |
|---|---|---|---|---|
| g1 | refused | correct | graph | graph |
| g2 | correct | correct | tie | graph |
| g3 | refused | refused | neither | graph |
| g4 | refused | correct | graph | graph |
| v1 | correct | refused | vector | vector |
| v2 | partial (0.67) | partial (0.67) | neither | vector |
| v3 | correct | refused | vector | vector |
| b1 | partial (0.57) | correct | graph | tie |
| b2 | refused | correct | graph | tie |
| b3 | refused | correct | graph | tie |

**What the run shows**
- The graph wins g1 and g4 as expected, and vector wins v1 and v3, where the reasons are prose and the graph refuses.
- Vector refused the single-fact questions b2 and b3. In both, none of the top 5 chunks came from an expected source, so the relevance check was right to refuse. Hybrid retrieval missing a one-line fact is the largest weakness in the vector system, and the main candidate for the milestone 7 change.
- g3 was refused by both systems. The graph flow linked no entities, because "incidents in 2026" names no catalog entity and the name fallback found nothing either.
- v2: both systems found the cause but not the follow-ups ("second reviewer" is missing). Vector retrieved the right document but not its Follow-ups chunk. The hit measure works at document level, so it still counts as a hit. A chunk-level hit would be stricter.
- g2: vector also got the correct answer, so the expected graph win became a tie.
- Faithfulness is 100% for both on answered questions, above the 90% target, but see the judge caveat above. Latency is far below 30 s.

**What went wrong**
- Two test mistakes in this milestone (a wrong expected median; a fake raising `FlowError`, which real models never raise). Fixed in the tests only.

**Check by hand**
- Read `eval/results.md` answer by answer, and fill `manual_correct` or `manual_faithful` in `results.csv` where you disagree, for example where key-fact matching is too strict. Then run `uv run python -m eval.run_eval --report-only`.
- Key-fact scoring is a substring match, so v2's "second reviewer" may be worded differently in an otherwise correct answer. Check the v2 and b1 answers.
- Skim the judge's reasons for the 12 answered rows; a self-judge can pass an unfaithful claim.

## Milestone 7: one improvement and a second run (v2)

**The one change: a context header on every chunk.**
- Diagnosis (read-only, before the change): for b2 ("Who leads the Observability Migration?") the expected document was not in the top 20 of the hybrid, vector-only or BM25-only retriever. Cause: ingest stripped headings (`strip_headers=True`) and kept them only as metadata, so neither embeddings nor BM25 ever saw a document's title or section name. The chunk holding "Lead: Dev Patel" never named the project; only 2 of 94 chunks named it at all.
- Fix: `chunk_document` now starts each chunk's text with `Title > Section` (for example `Project: Observability Migration > Problem`; just the title when the section is the title block). Citations still come from metadata. Applies to every chunk, so it is not specific to any question.
- Considered and rejected: top-k 5 to 10 (would not fix b2, which is absent from the top 20; dilutes precision), hybrid weights (BM25 cannot find b2 either), and a "whole category" linking prompt for g3 (aimed at one question's phrasing; left for later).
- Also added: `chunk_format` (now 2) in `index_meta.json`. `check_index` blocks retrieval with "Re-run ingest" if the index has an older or missing format, so a stale index cannot be used by mistake.
- SPEC section 4 now says headings are prepended to the indexed text, and section 6 notes the header is part of the stored text.
- Tests: updated the chunk tests; new tests for header format, title fallback, headers on split chunks, a regression test (a chunk whose body never names its project is found by BM25 through its header; I confirmed it fails on the old header-less chunks), and the format guard. 118 tests pass, none call a model.

**Predictions (written before the run) vs result**
- Predicted: b2, b3 and v2 move; vector accuracy from 3/10 to about 5 or 6; graph unchanged; some precision risk.
- Result: vector moved on five questions (b2, b3, v2 as predicted, plus b1 and g4), and none got worse. Graph rows are identical to v1, so there was no run-to-run noise on correctness.

**Results (v1 to v2)**

| | Accuracy | Faithfulness | Retrieval hit | Refusals | Median s | Max s |
|---|---|---|---|---|---|---|
| Vector v1 | 30% (3/10) | 100% (5/5) | 70% | 5 | 1.8 | 2.9 |
| Vector v2 | 80% (8/10) | 100% (8/8) | 100% | 2 | 1.4 | 15.4 |
| Graph v1 | 60% (6/10) | 100% (7/7) | 88% | 3 | 2.8 | 4.0 |
| Graph v2 | 60% (6/10) | 100% (7/7) | 88% | 3 | 2.8 | 11.3 |

- Expected winner matched on 7 of 10 questions (was 4 of 10): b1, b2, b3 are now ties as hypothesized, v2 goes to vector, and g2 and g4 are ties instead of graph wins.
- Still refused by vector: g1 and g3. Still refused by graph: g3, v1, v3 (v1 and v3 are the prose questions, as expected). g3 remains the open graph weakness (no entity named in the question).
- The g4 latency spike (vector 15.4 s, graph 11.3 s) hit both systems in the same run and is not tied to the change; both are under the 30 s target.

**Read the numbers with these caveats**
- **g4 vector is a false positive.** The key-fact score is a substring match. The answer names Elena Petrova only as an SOC 2 team member and concludes "no overlap can be established", which is the wrong conclusion. Read by hand, vector is 7/10, not 8/10, and g4 would go back to the graph (8 of 10 winners matched). I did not edit `manual_correct`; that call is yours.
- g2 vector matches all three ADRs but says the projects are "not stated", so it only half answers the question. It was the same in v1.
- Faithfulness is 100% for both systems, but the judge is the same model that wrote the answers.
- The corpus is 21 documents and 94 chunks, and there are 10 questions, so a one-question difference is a 10-point swing. The gain is large and consistent, but it is not a precise measurement.

**What went wrong**
- My first regression test failed on a tiny corpus because `rank_bm25` gives a term zero weight when it appears in half of the chunks. I added filler documents so the test behaves like a real corpus.
- My first attempt to confirm the test fails without the fix broke the test imports instead. I verified it differently, by building the old header-less chunks directly.

**Check by hand**
- Set `manual_correct=no` on g4 vector in `eval/results.csv` (or `results_v2.csv`) if you agree, then run `uv run python -m eval.run_eval --report-only`.
- Compare `eval/results_v1.md` and `eval/results_v2.md` side by side. Both runs are kept.

## Milestone 8: README and final check

**Built**
- `README.md`: the finding in the opening paragraph, quick start with every command, how the two flows work, the v1 and v2 results, limitations, layout, working rules and next steps.
- SPEC section 13: ticked the six criteria I verified. **The Graph tab criterion stays unticked**: tests and a live run confirm that the code draws a chart, but nobody has looked at the rendered picture yet.
- A bug fix found during this milestone (committed separately as `c43dac4`): when the embedding server failed at question time, the vector column showed only "Something went wrong (ConnectError)". `rag/llm.py` now has `embedding_error`, and the vector flow uses it, so the message names the embedding server and what to check (Ollama running, `EMBED_BASE_URL`, VPN or proxy, model pulled). The graph answer still appears when the vector system fails. 4 new tests; 122 pass.
- Applied your decision on g4: `manual_correct=no` for the v2 vector answer, reports regenerated with no model calls. Vector v2 accuracy is now 70% (7/10) and the expected winner matched on 8 of 10 questions. The two earlier figures (80%, 7 of 10) in the milestone 7 entry are the automatic ones.

**What went wrong**
- You reported that the app could not reach Ollama. I could not reproduce it: from my shell the server answered, a Both-mode question returned two correct answers, and no `EMBED_*`, `LLM_*` or proxy variables overrode `.env`. The cause is specific to how you launch the app. The new error message should now tell you which of the likely causes applies. If it still fails, send me the exact text shown in the Vector column.
- The guard test that keeps prompts out of the flow modules flagged the new error text in `llm.py`. That module holds error messages and no prompts, so I removed it from the guard's list. The two flow modules are still checked.

**Final checks**
- Clean clone, with no `.env` and no `data/`: `uv sync` installs, 122 tests pass, `corpus/verify.py` passes, and the app shows the readable missing-config message with no traceback.
- I searched the whole git history and every tracked file for the API key value: 0 occurrences. `.env`, `data/` and `.venv` are git-ignored and untracked.
- Style pass on the README: no banned words, no exclamation points.

**Check by hand**
- Run the app, ask g1 in Both mode, and look at the Graph tab. If the labels crowd, tell me and I will fix it; then the last SPEC checkbox can be ticked.
- Skim `README.md`, especially Limitations, and edit anything you would phrase differently.

## Whole-project summary

- **What exists.** A 67-node graph and 21 documents about a fictional company; two LangGraph flows that answer only from what they retrieve, cite it, and refuse otherwise; a Streamlit page with side-by-side answers and a subgraph tab; and an evaluation that scores accuracy, faithfulness, retrieval hit, refusals and latency, with hand overrides.
- **Milestones.** 1 config and page; 2 graph store; 3 vector ingest and hybrid retrieval; 4 both flows; 5 the UI; 6 evaluation and the first run; 7 one improvement and the second run; 8 this one. 122 tests, none of which call a live model.
- **Main finding.** Graph retrieval wins joins that span documents (g1, g4) and vector retrieval wins prose reasoning (v1 to v3), where the graph correctly refuses. On single facts the two tie. The largest single gain came from a plain indexing fix, not from either architecture: giving each chunk its document title and section heading raised vector accuracy from 30% to 70%.
- **What the evaluation cannot tell you yet.** The sample is 10 questions over 94 chunks, scoring is by substring, and the judge is the answering model. Differences of one question are noise.
- **What I would do next.** Link whole categories of entities for the graph (g3), then try the hybrid GraphRAG that gives the generator both the subgraph and the top passages.

## Milestone 9: graph improvements

**Built**
- Default expansion is now 3 hops (`graph_store.HOPS`), in SPEC sections 4 and 8 and in the README.
- `GRAPH_GENERATE_SYSTEM` asks for node names only, never relationship lines.
- `eval/heldout.yaml`: four questions written before any change (h1 and h2 whole categories, h3 and h4 three relationships deep). I dropped an unrelated source file from h2 and h3 by my own call; the earlier narrowing of b3 and v3 was yours.
- Runs: held-out baseline (v2), then v3 (3 hops) and v4 (citation rule), each on the main 10 and the held-out 4.
- 128 tests pass (up from 122).

**Predictions against results**
- Category linking (planned 9a): I predicted h1 and h2 would fail at the linking step. They passed at baseline, and g3 passed at 3 hops with no prompt change. I dropped 9a, because the only evidence for it was g3.
- 3 hops: predicted h3 and h4 would be fixed, g3 would stay refused, latency up about 1 s. h3 and h4 were fixed and latency rose about 0.5 to 1 s. **g3 was also fixed**, which I did not predict.
- Citation rule: predicted unverified citations would drop from 9 of 12 to 2 or fewer. They dropped to 5 of 12. The rest are `Type:Name` pairs. I stopped there rather than keep tuning wording.
- Vector held-out: I expected vector to answer h4. It refused all four.

**What went wrong**
- The first held-out run stalled for 14 minutes because the model host was unreachable; I stopped it and reran when you confirmed the servers were up. My first Ollama check used localhost, but the configured address is on the LAN.
- `write_outputs` crashed when the output folder didn't exist, which lost one complete held-out run. It now creates the folder (new test).
- Running the full eval overwrote `eval/results.csv`, so the g4 `manual_correct=no` edit is gone from the latest file. It is still in `results_v2.csv`. The v3 and v4 vector answer to g4 is a refusal, so no override is needed.
- Vector answers to g4, v2 and b1 changed between v2 and v3 with no vector code change. Vector accuracy on the main set is therefore 50% to 70% depending on the run.

**Check by hand**
- Open `eval/heldout/results_v4.md` and read the h3 and h4 answers.
- The expected-winner hypotheses for the held-out set were wrong for vector (it refused all four). Decide whether you want that set kept as is.
- Try the three-hop questions in the app.

## Milestone 9 correction: the vector index was empty

**What happened.** While explaining why vector refused g1, I printed each half of the hybrid retriever. The embedding half returned nothing, and the Chroma collection held 0 chunks. `data/index_meta.json` still said 94. I don't know when or why the collection emptied. A vector data file from the December 17 build was still on disk, but the Chroma database listed no chunks.

**What it invalidated.** The vector numbers in v3, v4 and the held-out v2, v3 and v4 runs came from keyword search only. The graph numbers are unaffected. The Milestone 9 entry and the README blamed "run-to-run noise" for vector changing between v2 and v3. That explanation was wrong, and both are corrected.

**What changed**
- Rebuilt the index with `uv run python -m rag.ingest`: 21 documents, 94 chunks.
- `check_index` now compares the chunks stored in Chroma with the index record and raises a readable `IndexMismatchError` that says to re-run ingest. 2 new tests; 130 pass.
- Reran everything as v5 (`eval/results_v5.*`, `eval/heldout/results_v5.*`). The v3 and v4 files stay as recorded.
- Applied `manual_correct=no` to the v5 vector answer for g4. It names Elena Petrova and then concludes that no overlap exists, the same false positive as in v2.

**v5 results (same code as v4)**
- Main set: vector 70% (7/10), graph 70% (7/10). Expected winner matched on 9 of 10 questions; the miss is g2, a tie.
- Vector is correct on v1, v2, v3, b1, b2, b3 and g2. It still refuses g1 and g3 and gets g4 wrong.
- Held-out: graph 100% (4/4), vector 0% (0/4). Vector answered h1 and h2 partly (recall 50% and 25%) and refused h3 and h4.
- With embeddings working, the top 5 for the g1 question are all incident chunks. The Kafka project documents still don't appear, so the g1 refusal stands.

**Check by hand**
- Open `eval/results_v5.md` and read the g4 vector answer.
- Decide whether to keep the `manual_correct=no` on g4.

## Experiment: chunk size 200, overlap 20

**What was tested.** `CHUNK_SIZE` was set to 200 and `CHUNK_OVERLAP` to 20 (from 2000 and 200), the index was rebuilt (116 chunks, up from 94), and both question sets were run. Nothing else changed. Output is in `eval/experiments/chunk_200_20/` (held-out results in its `heldout` folder). `eval/results.csv` and the v5 files were not touched. The settings were then restored and the index rebuilt at 2000/200; the code in the repo did not change.

**Predictions, written before the run:** 116 chunks; vector the same as v5 or lower; graph unchanged.

**Results**

| | v5 (2000/200) | 200/20 |
|---|---|---|
| Vector, main set | 70% (7/10) | 50% (5/10) |
| Vector, held-out | 0% (0/4) | 0% (0/4) |
| Graph, main set | 70% (7/10) | 70% (7/10) |
| Graph, held-out | 100% (4/4) | 100% (4/4) |

- v2 went from correct to partial (missing "second reviewer"), and b1 from correct to partial (missing Terraform and Grafana). g4 changed from a wrong answer to a refusal; it is incorrect in both runs.
- All predictions held. The graph is unaffected because it doesn't use the vector index.

**Likely cause, not proven.** On v2 the top 5 held two pieces of the same section, so a slot was repeated. On b1 the five slots filled with SOC 2 and decision-record chunks, and the chunks with the tools were not retrieved. Smaller chunks carry less text per slot. Citation labels name only the section, so a retrieved chunk can't be matched to the piece that holds a fact.

**Limits.** One run per setting. A two-question difference is small, and a rerun at the same setting was not tried. No settings between 200 and 2000 were tested. At 200, 22 of the 116 chunks come from splitting, so most sections were unchanged.

**Check by hand**
- Open `eval/experiments/chunk_200_20/results_chunk200.md` and read the v2 and b1 vector answers.
- Decide whether to test a middle setting (for example 400/40, which splits only one section).

## Fix: "vector store holds 0 chunks" after running ingest

**Symptom.** The app showed that the vector store held 0 chunks, and running `rag.ingest` did not clear it. When I looked, `data/chroma/` was missing while `index_meta.json` and `chunks.json` (written by a successful ingest 13 seconds earlier) still said 94 chunks.

**Findings**
- Only `build_index` deletes the index folder, and it did so *before* the slow embedding step. A rebuild that failed or was interrupted left the old record saying 94 chunks and no store. I could not see what started the second rebuild, so the trigger is not proven.
- `app.py` stored a failed load in `session_state` and never retried it. After ingest was fixed in a terminal, **Rerun** kept the session, so the old error stayed on screen. Refreshing the browser tab would have cleared it.
- Chroma keeps one open connection per folder for the life of a process. A test that rebuilt the index twice in one process failed with "attempt to write a readonly database" once the folder was moved. A long-running app can also hold a stale connection after another process rebuilds the folder. I could not reproduce the second case in a test, so it is a possible cause and not a confirmed one.

**Changes**
- `build_index` builds in `data/chroma.building` and swaps it in only after the embedding succeeds. A failed rebuild now leaves the previous index and its record untouched, and the error message says so.
- `forget_open_stores()` in `rag/retrieval.py` clears Chroma's open-connection cache. It is called before the index is built, after it is moved, before the chunk count is checked, and before the retriever opens the store.
- `app.py` retries a failed load on every rerun until it works.
- 3 new tests (a failed rebuild keeps the old index; a rebuild leaves no temporary folders and the moved index is searchable; the app recovers on rerun). 133 pass.

**Check by hand**
- Refresh the browser tab once, because the open session still holds the old error.
- If the "0 chunks" message returns, tell me what you did just before: clicking **Rebuild**, running ingest, or stopping a command.
