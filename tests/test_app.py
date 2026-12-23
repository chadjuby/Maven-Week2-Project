import pytest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from rag import graph_store, runtime
from rag.config import ConfigError, Settings
from rag.retrieval import IndexMissingError

APP = str(Path(__file__).resolve().parent.parent / "app.py")
G = graph_store.load_graph()
SETTINGS = Settings(
    llm_base_url="http://x/v1", llm_model="chat-m", llm_api_key="sk-test-key-xyz",
    embed_base_url="http://y:11434", embed_model="embed-m",
)


def vector_result(refused=False):
    return {
        "system": "vector", "answer": "Vector says Kafka [a.md#S]." if not refused else "I couldn't find this in the documents.",
        "refused": refused, "citations": [] if refused else ["a.md#S"], "unverified_citations": [],
        "retrieved": {"passages": [{"citation": "a.md#S", "text": "passage text"}]},
        "trace": [], "latency": 1.5,
    }


def graph_result(refused=False, linked=("inc_0314",)):
    sub = graph_store.expand(G, list(linked)) if linked else None
    return {
        "system": "graph", "answer": "Graph says Kafka [Kafka]." if not refused else "I couldn't find this in the knowledge graph.",
        "refused": refused, "citations": [] if refused else ["Kafka"], "unverified_citations": ["Redis"] if not refused else [],
        "retrieved": {"linked_ids": list(linked), "linked_entities": ["March 2026 payout delay"] if linked else [],
                      "link_method": "llm" if linked else "none", "context": "A -R-> B", "subgraph": sub},
        "trace": [], "latency": 2.5,
    }


class FakeFlow:
    def __init__(self, result):
        self.result = result

    def run(self, question):
        return self.result


@pytest.fixture
def patch(monkeypatch):
    def apply(vector=None, graph=None, build_error=None):
        monkeypatch.setattr("rag.config.load_settings", lambda *a, **k: SETTINGS)

        def build(settings=None):
            if build_error:
                raise build_error
            return runtime.Systems(
                SETTINGS, FakeFlow(vector or vector_result()), FakeFlow(graph or graph_result()),
                {"documents": 21, "chunks": 94, "nodes": 67, "edges": 129},
            )

        monkeypatch.setattr(runtime, "build_systems", build)

    return apply


def ask(at, question="Which projects use Kafka?", mode="Both"):
    at.radio[0].set_value(mode)
    at.text_input[0].set_value(question)
    next(b for b in at.button if b.label == "Ask").click()
    return at.run()


def fresh():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_page_renders_and_sidebar_shows_counts_and_models(patch):
    patch()
    at = fresh()
    assert not at.exception
    side = " ".join(m.value for m in at.sidebar.markdown)
    assert "94" in side and "129" in side and "chat-m" in side and "embed-m" in side
    page = side + " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.caption)
    assert "sk-test-key-xyz" not in page
    assert at.radio[0].value == "Both"


def test_both_mode_shows_two_answers_with_sources_and_timing(patch):
    patch()
    at = ask(fresh())
    assert not at.exception
    assert [s.value for s in at.subheader] == ["Vector RAG", "GraphRAG"]
    text = " ".join(m.value for m in at.markdown)
    assert "Vector says Kafka" in text and "Graph says Kafka" in text
    assert "`a.md#S`" in text and "`Kafka`" in text
    captions = " ".join(c.value for c in at.caption)
    assert "Time: 1.5 s" in captions and "Time: 2.5 s" in captions
    assert "Redis" in captions  # unverified citation is shown, not hidden
    assert len(at.expander) == 2


def test_graph_tab_draws_the_subgraph(patch):
    patch()
    at = ask(fresh())
    assert len(at.get("plotly_chart")) == 1


def test_vector_only_has_no_graph_and_says_so(patch):
    patch()
    at = ask(fresh(), mode="Vector")
    assert [s.value for s in at.subheader] == ["Vector RAG"]
    assert len(at.get("plotly_chart")) == 0
    assert any("Graph or Both" in i.value for i in at.info)


def test_refusals_are_shown_and_graph_without_entities_draws_nothing(patch):
    patch(vector=vector_result(refused=True), graph=graph_result(refused=True, linked=()))
    at = ask(fresh(), question="What is Copperline's stock price?")
    assert not at.exception
    warnings = [w.value for w in at.warning]
    assert "I couldn't find this in the documents." in warnings
    assert "I couldn't find this in the knowledge graph." in warnings
    assert len(at.get("plotly_chart")) == 0
    assert any("No entities were linked" in i.value for i in at.info)


def test_missing_index_shows_rebuild_hint_and_blocks_ask(patch):
    patch(build_error=IndexMissingError("No index found. Run: uv run python -m rag.ingest"))
    at = fresh()
    assert not at.exception
    assert any("No index found" in e.value for e in at.error)
    assert next(b for b in at.button if b.label == "Ask").disabled
    assert any("Rebuild" in i.value for i in at.info)


def test_unexpected_build_failure_is_readable(patch):
    patch(build_error=RuntimeError("secret sk-123"))
    at = fresh()
    assert not at.exception
    text = " ".join(e.value for e in at.error)
    assert "RuntimeError" in text and "sk-123" not in text


def test_config_error_is_shown_as_a_message(monkeypatch):
    def boom(*a, **k):
        raise ConfigError("Missing settings: LLM_MODEL. Copy .env.example to .env and fill them in.")

    monkeypatch.setattr("rag.config.load_settings", boom)
    at = fresh()
    assert not at.exception
    assert any("Missing settings" in e.value for e in at.error)


def test_dollar_amounts_are_not_rendered_as_latex(patch):
    r = vector_result()
    r["answer"] = "Payouts over $5,000 need two approvals; under $100 do not."
    patch(vector=r)
    at = ask(fresh(), mode="Vector")
    assert any(r"\$5,000" in m.value for m in at.markdown)


def test_a_failed_load_is_retried_on_the_next_rerun(monkeypatch):
    monkeypatch.setattr("rag.config.load_settings", lambda *a, **k: SETTINGS)
    state = {"broken": True}

    def build(settings=None):
        if state["broken"]:
            raise IndexMissingError("No index found. Run: uv run python -m rag.ingest")
        return runtime.Systems(
            SETTINGS, FakeFlow(vector_result()), FakeFlow(graph_result()),
            {"documents": 21, "chunks": 94, "nodes": 67, "edges": 129},
        )

    monkeypatch.setattr(runtime, "build_systems", build)
    at = fresh()
    assert any("No index found" in e.value for e in at.error)
    state["broken"] = False  # the index was fixed outside the app
    at.run()  # a plain rerun keeps the session
    assert not at.error
    assert not next(b for b in at.button if b.label == "Ask").disabled
