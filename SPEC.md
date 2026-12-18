# Org Knowledge: GraphRAG vs. Vector RAG

Version 1.0 · Week 2 project, Mastering Agentic AI (The Gen Academy)
Project 3 (GraphRAG for Organizational Knowledge) · Track 2 (LangChain + LangGraph)

## 1. One-liner

My RAG app helps engineers and managers answer who-did-what and why questions about people, projects, decisions and incidents from a 21-document internal wiki and its knowledge graph, in a Streamlit app, with 90% faithfulness and answers in under 30 seconds.

**Design rule:** both systems answer only from what they retrieve. When the retrieved context doesn't contain the answer, they say so.

## 2. What this project shows

The same 10 questions go to two systems over the same knowledge:
- **Vector RAG:** retrieves passages from the documents.
- **GraphRAG:** retrieves the relevant part of a knowledge graph.

The point is the comparison: which questions each answers better, and why.

## 3. Dataset

`corpus/` holds a **fictional** company, Copperline, which runs employer-sponsored education and wellness reimbursement programs. Every person, team, project, decision and incident is invented. Tool names (PostgreSQL, Kafka and so on) are real public products.

| File | Contents |
|---|---|
| `corpus/org.yaml` | Ground truth: 67 nodes (13 people, 4 teams, 4 services, 9 tools, 7 projects, 6 decisions, 3 incidents, 21 documents) and 129 relationships. Each relationship names the document that states it. |
| `corpus/docs/*.md` | 21 documents written from the same facts: 4 team pages, 7 project briefs, 6 decision records (ADRs), 3 incident reviews and 1 meeting note. Facts are spread across documents the way real wikis spread them. |
| `corpus/verify.py` | Checks that every relationship is stated in its document, and prints the expected answers for the graph questions. |

**Do not edit `org.yaml` and the documents separately.** If a fact changes, change both, then run `corpus/verify.py`.

### Relationship types

| Relationship | Example |
|---|---|
| MANAGES, MEMBER_OF, SUPPORTS | Maya Chen MANAGES Payments |
| OWNS, RUNS | Payments OWNS payout-service; Payments RUNS Payout Ledger Rewrite |
| LEADS, WORKS_ON | Luis Ortega LEADS Payout Ledger Rewrite |
| USES, CHANGES, REPLACES, SENDS_EVENTS_TO | Payout Ledger Rewrite USES PostgreSQL |
| PROPOSED, APPROVED, FOR_PROJECT, CHOSE, REJECTED, RESULTED_FROM | Marcus Hale APPROVED ADR-012 |
| AFFECTED, CAUSED_BY, COMMANDED, RESPONDED_TO | March 2026 payout delay CAUSED_BY Kafka |
| DESCRIBES | project_payout_ledger_rewrite.md DESCRIBES Payout Ledger Rewrite |

## 4. Framework (from the handout)

| Field | Decision |
|---|---|
| Use case | An engineer or manager asks who worked on what, who decided what, what caused an incident and why, in a Streamlit app. |
| Corpus | 21 Markdown documents and a 67-node graph for one fictional company, in English. `org.yaml` is the source of truth. |
| Ingestion + cleaning | Documents are loaded from `corpus/docs/`. Each chunk's text starts with a context header (document title and section heading) so embeddings and BM25 can see what it is about; the file name and section also stay as metadata for citations. Nothing else needs cleaning. The graph is built from `org.yaml` directly. |
| Ingestion + freshness | Static dataset. Re-running ingest rebuilds both the vector index and the graph. |
| Chunking + embedding | Split on Markdown headings, then to at most about 500 tokens with 50 overlap, since the documents are short. Each chunk keeps its file name and section heading. Embeddings: `nomic-embed-text` on Ollama (section 6). |
| Retrieve | **Vector:** Chroma plus BM25, combined with `EnsembleRetriever` (0.5 / 0.5), top 5. **Graph:** entity linking, then all nodes within 3 hops (section 8). |

## 5. Tech stack

| Concern | Choice |
|---|---|
| Language and packages | Python 3.12, uv only |
| Framework | LangChain (loaders, splitter, retrievers) and LangGraph (both answer flows) |
| Graph | NetworkX `MultiDiGraph`, built in memory from `org.yaml` |
| Vector store | Chroma (`langchain-chroma`), persisted at `data/chroma/` |
| Keyword search | `BM25Retriever` (`rank_bm25`) |
| Chat model | Strata, an OpenAI-compatible server, through `langchain-openai` `ChatOpenAI(base_url=...)` |
| Embeddings | `nomic-embed-text` on Ollama, through `langchain-ollama` `OllamaEmbeddings` |
| UI | Streamlit |
| Config | `python-dotenv` |
| Tests | pytest |

## 6. Configuration

`.env` (git-ignored):

```
LLM_BASE_URL=        # Strata, OpenAI-compatible, ends in /v1
LLM_MODEL=
LLM_API_KEY=
EMBED_BASE_URL=      # Ollama, e.g. http://<server>:11434 (no /v1, no key)
EMBED_MODEL=nomic-embed-text
```

- Chat temperature 0, timeout 120 seconds.
- **nomic-embed-text needs task prefixes.** Embed chunks as `"search_document: " + text` and queries as `"search_query: " + text`. Prefixes go only into what is sent for embedding. Stored text, BM25 and citations use the text without these prefixes (the context header above is part of the stored text).
- The embedding model's name is stored with the index. If `.env` names a different model, querying is blocked until ingest is re-run.
- Don't use `mxbai-embed-large`: its 512-token limit is too close to the chunk size.

## 7. Vector RAG flow (LangGraph)

```
question → retrieve (hybrid, top 5) → check_relevance ─┬─ yes → generate → answer + [file#section] citations
                                                        └─ no  → refuse
```

- **check_relevance:** one LLM call. Do these passages contain what's needed to answer? Anything but `yes` counts as `no`.
- **generate:** uses only the passages and cites `[file.md#Section]` for each fact. If the passages answer only part of the question, it answers that part and says what's missing.
- **refuse:** "I couldn't find this in the documents." No LLM call.

## 8. GraphRAG flow (LangGraph)

```
question → link_entities → expand (3 hops) → check_relevance ─┬─ yes → generate → answer + [node] citations
                                                               └─ no  → refuse
```

1. **link_entities:** the LLM gets the question and a catalog of every non-document node (id, type, name and aliases; about 46 lines) and returns the ids of the nodes the question refers to, as JSON. Ids not in the catalog are dropped. If none remain, try a case-insensitive name and alias match on the question text. If that also finds nothing, refuse.
2. **expand:** take every node within 3 hops of the linked nodes (2 hops missed answers that sit three relationships away, such as incident → service → team → manager), following edges in both directions. **Don't expand through Document nodes**, which would connect almost everything. Cap the result at 150 edges; when over the cap, keep 1-hop edges first.
3. **Serialize** the subgraph as one line per edge, with node types and edge properties:
   `Person:Marcus Hale -APPROVED-> Decision:ADR-012: PostgreSQL for the payout ledger`
   Then add node properties (title, dates, status, severity) as `Node: key=value` lines. Then list the documents that DESCRIBE any node in the subgraph, as sources.
4. **check_relevance** and **refuse:** same as the vector flow.
5. **generate:** uses only the listed facts and cites node names. For "why" and "how" questions, the graph often lacks the reasoning; the answer must say so rather than guess.

## 9. User interface

One Streamlit page:
- A question box and a toggle: **Vector**, **Graph** or **Both** (side by side). Default is Both.
- Each answer shows its citations, the time taken, and an expander with what was retrieved: passages for vector; linked entities and the serialized subgraph for graph.
- A **Graph** tab draws the subgraph used for the last answer, with nodes colored by type. Use `pyvis` or Plotly with a NetworkX layout.
- The sidebar shows document, chunk, node and edge counts, both model names, and a Rebuild button.
- Errors appear as readable messages, never stack traces.

## 10. Evaluation

`eval/questions.yaml` holds 10 questions in three groups, each with an expected answer, key facts and an expected winner written before the build:

| Group | Count | What it tests |
|---|---|---|
| graph | 4 | Multi-hop, joins and set intersections across documents |
| vector | 3 | "Why" and "what happened" answers in document prose |
| both | 3 | Single facts either system should find |

`uv run python -m eval.run_eval` sends every question through both systems and writes `eval/results.csv` and `eval/results.md` with, per question and system:

| Measure | How |
|---|---|
| Key-fact recall | Share of `key_facts` present in the answer, case-insensitive |
| Correct | Yes if key-fact recall is 100%; overridable by hand in a `manual_correct` column |
| Faithful | An LLM judge checks every claim against the retrieved context (yes/no plus reason); overridable in `manual_faithful` |
| Refused | Whether the system refused |
| Retrieval hit | Vector: an expected source document is in the top 5. Graph: every node named in the key facts is in the subgraph. |
| Latency | Seconds |

The summary reports, for each system and each group: accuracy, faithfulness, retrieval hit rate, and median and maximum latency. It also reports **which system won each question** and whether that matches `expected_winner`.

**Iteration:** after the first run, change one thing (hop depth, edge cap, chunk size, top-k or a prompt), re-run, and keep `results_v1.md` and `results_v2.md`.

## 11. Project structure

```
(repo root)/
├── app.py
├── rag/
│   ├── config.py
│   ├── ingest.py           # documents → chunks → Chroma; CLI: uv run python -m rag.ingest
│   ├── retrieval.py        # prefixed embeddings, index model check, hybrid retriever
│   ├── graph_store.py      # org.yaml → NetworkX; entity catalog; k-hop expansion; serialization
│   ├── llm.py              # chat model factory, relevance and citation parsing, FlowError
│   ├── vector_flow.py      # LangGraph flow for vector RAG
│   ├── graph_flow.py       # LangGraph flow for GraphRAG
│   ├── runtime.py          # builds the flows, runs the selected systems, readable errors
│   ├── viz.py              # Plotly figure for the subgraph
│   └── prompts.py          # all prompts in one place
├── eval/
│   ├── questions.yaml
│   └── run_eval.py
├── corpus/                 # org.yaml, docs/, verify.py
├── tests/
├── data/                   # Chroma index (git-ignored)
├── docs/                   # BUILD_LOG.md, class doc
├── SPEC.md · CLAUDE.md · README.md · .env.example · .gitignore
```

## 12. Testing

- The graph loads with 67 nodes and 129 edges, and `corpus/verify.py` passes.
- 2-hop expansion around `inc_0314` contains Kafka and both Kafka projects, and never expands through Document nodes.
- The edge cap keeps 1-hop edges first.
- Entity linking drops ids not in the catalog and falls back to name matching.
- Serialization produces one line per edge in the format in section 8.
- Chunks keep file name and section heading; embedding prefixes are applied only to embedding input.
- Both flows route to `refuse` when the relevance check returns anything but `yes`.
- Key-fact scoring is case-insensitive and computes recall correctly.
- No test calls a live model or embeddings endpoint.

## 13. Acceptance criteria

- [x] `uv run python -m rag.ingest` builds the vector index and graph and prints their counts.
- [x] In Both mode, g1 ("Which projects use the tool that caused the March 2026 payout delay?") shows two answers side by side, each with sources and timing.
- [x] The Graph tab draws the subgraph used for the last answer.
- [x] "What is Copperline's stock price?" is refused by both systems.
- [x] `eval/run_eval.py` produces results for all 10 questions on both systems, with the measures in section 10.
- [x] Two evaluation runs exist, before and after one change.
- [x] `uv run pytest` passes, and no API key is in the repo or its history.

## 14. Build order

Commit after each milestone.
1. uv project, config, empty Streamlit page.
2. Graph store: load, catalog, expansion, serialization, with tests.
3. Vector ingest and hybrid retrieval, with tests.
4. Both LangGraph flows and prompts, with tests.
5. Streamlit page with side-by-side answers and the Graph tab.
6. Evaluation script and first run.
7. One improvement and second run.
8. README and final check.

## 15. Later (if time allows)

- **LLM graph extraction:** build a second graph from the documents with LangChain's `LLMGraphTransformer`, compare it with `org.yaml` (precision and recall of edges), and run the 10 questions on it.
- **Hybrid GraphRAG:** give the generator both the subgraph and the top passages, and compare it with the other two.
- Text-to-query (the LLM writes the graph query) instead of entity linking plus expansion.
