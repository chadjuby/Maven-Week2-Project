# Working rules for Claude Code

This repo compares **GraphRAG and vector RAG** over a fictional company's knowledge. `SPEC.md` is the source of truth. Read it before any work.

## How we work
1. **Plan before code.** For each milestone in SPEC.md section 14, say which files you'll create or change and how you'll test them. Wait for my go-ahead.
2. **One milestone at a time, committed when done.** Commit after each milestone with a clear message, so the history shows the build step by step.
3. **Ask when the spec is unclear or wrong.** Propose a spec change and explain why instead of filling gaps with assumptions.
4. **Update the build log.** After each milestone, append to `docs/BUILD_LOG.md`: what was built, what went wrong, what changed, and what I should check by hand.

## Rules
- **uv only.** `uv add`, `uv run`. No pip, venv, conda or requirements.txt.
- **Don't change the dataset casually.** `corpus/org.yaml` and `corpus/docs/` must agree. If one changes, change both and run `uv run python corpus/verify.py corpus`.
- **Don't tune the systems to the evaluation questions.** No question-specific prompts, rules or shortcuts. A change must be one we'd make for any question.
- **Both systems answer only from what they retrieved, with citations,** and refuse when the context doesn't contain the answer.
- **Never store, print or commit API keys.**
- **Tests never call live model or embedding endpoints.** Use fakes.
- **Keep the layout in SPEC.md section 11** and all prompts in `rag/prompts.py`.
- **Show errors as readable messages**, never stack traces in the UI.

## Commands
- Check the dataset: `uv run python corpus/verify.py corpus`
- Build the index and graph: `uv run python -m rag.ingest`
- Run the app: `uv run streamlit run app.py`
- Run the evaluation: `uv run python -m eval.run_eval`
- Run tests: `uv run pytest`
