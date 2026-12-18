# Org knowledge: GraphRAG vs. vector RAG

This project compares two ways to answer questions about a company's people, projects, decisions, and incidents: vector RAG (retrieval-augmented generation over document passages) and GraphRAG (retrieval over a knowledge graph). Both systems answer from the same fictional company's knowledge, show citations, and refuse when what they retrieved doesn't contain the answer.

**Result in one paragraph.** GraphRAG wins when an answer needs joins across documents, such as "which projects use the tool that caused this incident?" Vector RAG wins when the answer is reasoning written in prose, such as "why did the team choose PostgreSQL?", where the graph correctly refuses. For single facts, the two systems tie once the vector index is built well. The first evaluation run showed vector RAG at 30% accuracy. One fix, adding each document's title and section heading to the text that is indexed, raised it to 70%. See [Results](#results).

Copperline, the company in the dataset, is fictional. Every person, team, project, decision, and incident is invented. Tool names such as PostgreSQL and Kafka are real public products.

## Quick start

You need [uv](https://docs.astral.sh/uv/), a chat model behind an OpenAI-compatible endpoint, and an [Ollama](https://ollama.com/) server with the `nomic-embed-text` model pulled.

1. Install the dependencies:

   ```
   uv sync
   ```

2. Copy `.env.example` to `.env` and fill in the endpoints, model name, and API key. `.env` is git-ignored. Don't commit it.

3. Check the dataset:

   ```
   uv run python corpus/verify.py corpus
   ```

4. Build the vector index and the graph:

   ```
   uv run python -m rag.ingest
   ```

   Ingest prints the document, chunk, node, and edge counts. Run it again after you change `EMBED_MODEL` or the documents.

5. Run the app:

   ```
   uv run streamlit run app.py
   ```

6. Run the tests, which never call a live model or embedding endpoint:

   ```
   uv run pytest
   ```

7. Run the evaluation:

   ```
   uv run python -m eval.run_eval --label v1
   ```

   The command writes `eval/results.csv` and `eval/results.md`. With `--label`, it also saves `results_<label>.csv` and `.md`.

   To override a score by hand, fill `manual_correct` or `manual_faithful` in `results.csv` with `yes` or `no`. Then run `uv run python -m eval.run_eval --report-only` to rebuild the report without calling any model.

## How the two systems work

Both flows are LangGraph graphs. Each has a relevance check, and anything other than a plain `yes` leads to a refusal. A refusal makes no further model call.

```
Vector:  question → retrieve (BM25 + Chroma, top 5) → check relevance ─┬─ yes → generate → answer + [file#section]
                                                                        └─ no  → refuse

Graph:   question → link entities → expand 3 hops → check relevance ───┬─ yes → generate → answer + [node name]
                                                                        └─ no  → refuse
```

- **Vector.** Ingest splits each document on Markdown headings. Each chunk starts with a header, `Document title > Section`, so that search can see what the chunk is about. Chroma stores the embeddings (`nomic-embed-text`, with its task prefixes), and BM25 searches the same chunks. The two result lists are combined 0.5 / 0.5.
- **Graph.** The language model matches the question to entities in a catalog of 46 nodes. If that fails, the flow falls back to name and alias matching. It then collects every node within three hops, in both directions, and never expands through document nodes. It caps the result at 150 edges and keeps the closest edges first.
- **Citations.** The app checks each citation against what was retrieved. Citations that match appear as citations. Citations that don't match appear separately as "not found in what was retrieved."

## Results

The evaluation sends 10 questions through both systems: 4 that need joins (graph), 3 that need prose reasoning (vector), and 3 single facts (both). `eval/questions.yaml` holds the questions, expected answers, and the expected winner for each, written before the build.

| | v1 accuracy | v2 accuracy | Faithfulness (v2) | Retrieval hit (v2) | Median / max seconds (v2) |
|---|---|---|---|---|---|
| Vector | 30% (3/10) | 70% (7/10) | 100% (8/8 answered) | 100% | 1.4 / 15.4 |
| Graph | 60% (6/10) | 60% (6/10) | 100% (7/7 answered) | 88% (7/8) | 2.8 / 11.3 |

**The one change between v1 and v2.** Ingest used to strip headings and keep them only as metadata, so neither BM25 nor the embeddings saw a document's title. A chunk that said "Lead: Dev Patel" never named the project it belonged to. Adding `Title > Section` to the start of each chunk changed five vector answers and made none worse. Four moved from wrong or refused to correct. The fifth, g4, moved from a refusal to an answer that names the right person but draws the wrong conclusion. The graph results didn't change.

**Which system won.** The expected winner matched on 9 of 10 questions in v5 (8 of 10 in v2, 4 of 10 in v1). The one miss is g2, a tie where I expected the graph.

| Question type | Result in v2 |
|---|---|
| Joins (g1, g4) | The graph wins. |
| Joins (g2) | Tie. Vector names all three decisions, but doesn't give the project for ADR-012. |
| Joins (g3) | Both systems refuse in v2. The graph answers it from v3 on (3 hops). |
| Prose reasoning (v1, v2, v3) | Vector wins. The graph holds who and what, but not why, and it refuses on v1 and v3. |
| Single facts (b1, b2, b3) | Tie. |

Read `eval/results_v1.md` and `eval/results_v2.md` for every answer and the judge's reasons. The commands above reproduce both runs.

### Graph improvements (v3 and v4)

Two graph changes followed the v2 run, each measured on its own. A second set of four questions, `eval/heldout.yaml`, was written before either change and checks that the gains aren't limited to the 10 main questions.

| Run | Change | Main graph | Main vector | Held-out graph | Held-out vector |
|---|---|---|---|---|---|
| v2 | Baseline | 60% (6/10) | 70% (7/10) | 50% (2/4) | 0% (0/4) |
| v3 | Expand 3 hops instead of 2 | 70% (7/10) | 50% (5/10) * | 100% (4/4) | 0% (0/4) * |
| v4 | Cite node names only | 70% (7/10) | 50% (5/10) * | 100% (4/4) | 0% (0/4) * |
| v5 | Same code as v4, vector index rebuilt | 70% (7/10) | 70% (7/10) | 100% (4/4) | 0% (0/4) |

\* Invalid for vector. The Chroma index was empty during v3 and v4 (and the held-out v2 run), so the vector flow used keyword search only. The graph columns are unaffected.

- **Three hops.** Questions such as "who manages the team that owns the service affected by this incident?" sit three relationships from the named entity. At two hops the graph refused h3 and h4. At three it answers both, and it also answers g3. Median latency rose by about a second (2.8 to 3.3 seconds on the main set).
- **Citation format.** Answers with citations that don't match a retrieved node fell from 9 of 12 to 5 of 12. The remaining ones cite `Type:Name` pairs such as `Team:Payments`.
- **The empty index.** Vector fell from 70% in v2 to 50% in v3 although its code didn't change. I first blamed run-to-run model noise. That was wrong: the Chroma collection held 0 chunks, so the hybrid retriever returned keyword results only. I don't know when or why it emptied. After `uv run python -m rag.ingest`, v5 gives 70% (7/10). `check_index` now compares the stored chunk count with the index record and stops with a readable message if they differ.
- **Not tested.** Linking a whole category from a question that names no entity ("incidents in 2026"). g3 passed without it, because the linker already returned all three incidents. I didn't change that prompt, because nothing in the held-out set needed it.
- **Bias to know about.** g3 motivated the depth change, so the main-set gain is optimistic. The held-out gain is the fairer number.

## Limitations

- **Small sample.** The corpus has 21 documents and 94 chunks, and the evaluation has 10 questions. One question moves a rate by 10 points. Treat the results as a clear illustration, not a precise measurement.
- **Substring scoring.** Correctness checks that key facts appear in the answer. That check passes some wrong answers. In v2, the vector answer to g4 names the right person but concludes that no overlap exists. I marked it incorrect by hand. The report shows it as `no (manual)`.
- **Self-judging.** The language model that writes the answers also judges their faithfulness, so the 100% figures may be generous. Refusals are not judged and don't count toward the faithfulness rate.
- **g3 refuses in both systems.** The question says "incidents in 2026" and names no entity, so the graph flow links nothing. Linking whole categories ("all incidents") is the most useful next improvement for the graph side.
- **Graph citations.** In 5 of 7 answered questions, the graph answer cites full edge text instead of a node name. The app shows those as unverified.
- **Retrieval hit works at document level.** A hit means the right file was retrieved, not that the right chunk was.
- **Deprecated package.** `BM25Retriever` comes from `langchain-community`, which prints a deprecation warning. It works, and replacing it is a cleanup task.

## Repository layout

```
app.py                  Streamlit page: Vector / Graph / Both, Graph tab
rag/
  config.py             settings from .env, with readable errors
  ingest.py             documents → chunks → Chroma (CLI)
  retrieval.py          embeddings with task prefixes, index checks, hybrid retriever
  graph_store.py        org.yaml → NetworkX, catalog, expansion, serialization
  llm.py                chat model factory, relevance and citation parsing, errors
  vector_flow.py        LangGraph flow for vector RAG
  graph_flow.py         LangGraph flow for GraphRAG
  runtime.py            builds the flows and runs the selected systems
  viz.py                Plotly figure for the subgraph
  prompts.py            every prompt in one place
eval/                   questions.yaml, heldout.yaml, run_eval.py, results_v1..v4.*, heldout/
corpus/                 org.yaml (ground truth), docs/ (21 documents), verify.py
tests/                  pytest suite; uses fakes, never a live endpoint
docs/BUILD_LOG.md       what was built at each milestone, what went wrong, and what changed
SPEC.md                 the specification
CLAUDE.md               working rules
```

## Rules this project follows

- Both systems answer only from what they retrieved, with citations, and refuse when the context doesn't contain the answer.
- No prompt, rule, or shortcut targets a specific evaluation question. A change must be one you would make for any question.
- `corpus/org.yaml` and `corpus/docs/` always agree. Run `corpus/verify.py` after any change to either.
- The app shows errors as readable messages, never as stack traces.
- Nothing stores, prints, or commits an API key.

## Next steps

- Link whole categories of entities for the graph (for example, "all incidents").
- Give the generator both the subgraph and the top passages, and compare that hybrid with the two systems here.
- Build a second graph from the documents with an LLM extractor, and compare it with `org.yaml`.
- Let the model write the graph query instead of linking entities and expanding.
