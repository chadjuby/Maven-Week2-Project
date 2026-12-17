import pytest
from langchain_core.documents import Document

from rag import prompts
from rag.llm import FlowError
from rag.vector_flow import VectorFlow
from tests.fakes import FakeLLM, FakeRetriever

DOCS = [
    Document(page_content="Luis Ortega proposed PostgreSQL.", metadata={"source": "adr_012.md", "section": "Decision"}),
    Document(page_content="DynamoDB limits transactions.", metadata={"source": "adr_012.md", "section": "Options"}),
]


def flow(relevance, answer="Postgres was chosen [adr_012.md#Decision].", docs=DOCS):
    llm = FakeLLM(
        {
            prompts.VECTOR_RELEVANCE_SYSTEM: relevance,
            prompts.VECTOR_GENERATE_SYSTEM: answer,
        }
    )
    return VectorFlow(llm, FakeRetriever(docs)), llm


def test_yes_generates_with_verified_citations():
    f, llm = flow("yes")
    r = f.run("Why PostgreSQL?")
    assert not r["refused"]
    assert r["trace"] == ["retrieve", "check_relevance", "generate"]
    assert r["citations"] == ["adr_012.md#Decision"]
    assert r["unverified_citations"] == []
    assert r["retrieved"]["passages"][0]["citation"] == "adr_012.md#Decision"
    assert r["latency"] >= 0


@pytest.mark.parametrize("reply", ["no", "No.", "maybe", "", "Yes, but only partly", "yes no", "garbage"])
def test_anything_but_yes_refuses_without_generating(reply):
    f, llm = flow(reply)
    r = f.run("What is the stock price?")
    assert r["refused"] and r["answer"] == prompts.REFUSE_VECTOR
    assert r["trace"] == ["retrieve", "check_relevance", "refuse"]
    assert llm.called(prompts.VECTOR_GENERATE_SYSTEM) == 0
    assert r["citations"] == []


@pytest.mark.parametrize("reply", ["yes", "Yes", " YES. ", "yes\n"])
def test_yes_variants_pass(reply):
    f, _ = flow(reply)
    assert not f.run("q")["refused"]


def test_refuse_makes_no_llm_call():
    f, llm = flow("no")
    f.run("q")
    assert len(llm.calls) == 1  # only the relevance check


def test_invented_citations_are_flagged_not_trusted():
    f, _ = flow("yes", answer="Fact [adr_012.md#Decision] and [made_up.md#Nope].")
    r = f.run("q")
    assert r["citations"] == ["adr_012.md#Decision"]
    assert r["unverified_citations"] == ["made_up.md#Nope"]


def test_generate_prompt_contains_only_retrieved_passages():
    f, llm = flow("yes")
    f.run("Why PostgreSQL?")
    human = [h for s, h in llm.calls if s == prompts.VECTOR_GENERATE_SYSTEM][0]
    assert "[adr_012.md#Decision]" in human and "Luis Ortega proposed PostgreSQL." in human
    assert "Why PostgreSQL?" in human
    assert "Kafka" not in human


def test_model_failure_is_a_readable_flow_error_without_key():
    class Boom(Exception):
        pass

    Boom.__name__ = "APIConnectionError"
    llm = FakeLLM({prompts.VECTOR_RELEVANCE_SYSTEM: Boom("secret sk-123 at http://host")})
    f = VectorFlow(llm, FakeRetriever(DOCS))
    with pytest.raises(FlowError) as exc:
        f.run("q")
    assert "reach the model" in str(exc.value)
    assert "sk-123" not in str(exc.value)


@pytest.mark.parametrize(
    "exc_name, expected",
    [
        ("ConnectError", "Could not reach the embedding server at http://ollama:11434"),
        ("ConnectTimeout", "timed out"),
        ("ResponseError", "EMBED_MODEL"),
        ("ValueError", "embedding step failed (ValueError)"),
    ],
)
def test_embedding_failures_name_the_embedding_server(exc_name, expected):
    class BrokenRetriever:
        def invoke(self, query):
            raise type(exc_name, (Exception,), {})("secret sk-123 detail")

    llm = FakeLLM({})
    f = VectorFlow(llm, BrokenRetriever(), embed_where="http://ollama:11434")
    with pytest.raises(FlowError) as exc:
        f.run("q")
    assert expected in str(exc.value)
    assert "sk-123" not in str(exc.value)
    assert llm.calls == []  # nothing was sent to the chat model
