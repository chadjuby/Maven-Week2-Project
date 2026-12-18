import pytest

from rag import graph_store, prompts
from rag.graph_flow import GraphFlow, parse_ids
from rag.llm import FlowError
from tests.fakes import FakeLLM


@pytest.fixture(scope="module")
def graph():
    return graph_store.load_graph()


def flow(graph, link, relevance="yes", answer="Kafka caused it [Kafka].", **kwargs):
    llm = FakeLLM(
        {
            prompts.GRAPH_LINK_SYSTEM: link,
            prompts.GRAPH_RELEVANCE_SYSTEM: relevance,
            prompts.GRAPH_GENERATE_SYSTEM: answer,
        }
    )
    return GraphFlow(llm, graph, **kwargs), llm


def test_full_path_generates_with_node_citations(graph):
    f, llm = flow(graph, '{"ids": ["inc_0314"]}')
    r = f.run("What caused the March 2026 payout delay?")
    assert not r["refused"]
    assert r["trace"] == ["link_entities", "expand", "check_relevance", "generate"]
    assert r["retrieved"]["linked_ids"] == ["inc_0314"]
    assert r["retrieved"]["linked_entities"] == ["March 2026 payout delay"]
    assert r["retrieved"]["link_method"] == "llm"
    assert "-CAUSED_BY-> Tool:Kafka" in r["retrieved"]["context"]
    assert r["citations"] == ["Kafka"]
    assert r["unverified_citations"] == []


def test_link_prompt_gets_catalog_and_generate_gets_only_the_subgraph(graph):
    f, llm = flow(graph, '{"ids": ["inc_0314"]}', hops=2)
    f.run("What caused the March 2026 payout delay?")
    link_human = [h for s, h in llm.calls if s == prompts.GRAPH_LINK_SYSTEM][0]
    assert "tool_postgres | Tool | PostgreSQL" in link_human
    gen_human = [h for s, h in llm.calls if s == prompts.GRAPH_GENERATE_SYSTEM][0]
    assert "Kafka" in gen_human
    assert "Vanta" not in gen_human  # not within 2 hops of the incident


def test_invented_and_document_ids_are_dropped(graph):
    f, _ = flow(graph, '{"ids": ["made_up", "doc_adr_012", "tool_kafka"]}')
    r = f.run("Tell me about Kafka")
    assert r["retrieved"]["linked_ids"] == ["tool_kafka"]
    assert r["retrieved"]["link_method"] == "llm"


@pytest.mark.parametrize(
    "link", ['{"ids": ["made_up"]}', '{"ids": []}', "not json at all", '{"ids": "inc_0314"}', ""]
)
def test_falls_back_to_name_matching_when_no_valid_ids(graph, link):
    f, _ = flow(graph, link)
    r = f.run("What happened in INC-2026-0314?")
    assert r["retrieved"]["linked_ids"] == ["inc_0314"]
    assert r["retrieved"]["link_method"] == "name_match"
    assert not r["refused"]


def test_no_entities_refuses_without_relevance_or_generate_calls(graph):
    f, llm = flow(graph, '{"ids": []}')
    r = f.run("What is Copperline's stock price?")
    assert r["refused"] and r["answer"] == prompts.REFUSE_GRAPH
    assert r["trace"] == ["link_entities", "refuse"]
    assert llm.called(prompts.GRAPH_RELEVANCE_SYSTEM) == 0
    assert llm.called(prompts.GRAPH_GENERATE_SYSTEM) == 0
    assert r["retrieved"]["link_method"] == "none"


@pytest.mark.parametrize("reply", ["no", "maybe", "", "Yes, but partly", "garbage"])
def test_anything_but_yes_refuses(graph, reply):
    f, llm = flow(graph, '{"ids": ["inc_0314"]}', relevance=reply)
    r = f.run("What caused the March 2026 payout delay?")
    assert r["refused"] and r["trace"][-1] == "refuse"
    assert llm.called(prompts.GRAPH_GENERATE_SYSTEM) == 0
    assert len(llm.calls) == 2  # link + relevance; refuse makes no call


def test_invented_citations_are_flagged(graph):
    f, _ = flow(graph, '{"ids": ["inc_0314"]}', answer="[Kafka] and [Redis] and [incident_2026_03_14_payout_delay.md]")
    r = f.run("What caused the March 2026 payout delay?")
    assert r["citations"] == ["Kafka", "incident_2026_03_14_payout_delay.md"]
    assert r["unverified_citations"] == ["Redis"]


def test_subgraph_never_contains_documents(graph):
    f, _ = flow(graph, '{"ids": ["inc_0314"]}')
    sub = f.run("q")["retrieved"]["subgraph"]
    assert all(sub.nodes[n]["type"] != "Document" for n in sub.nodes)


def test_model_failure_is_readable(graph):
    class Boom(Exception):
        pass

    Boom.__name__ = "APITimeoutError"
    llm = FakeLLM({prompts.GRAPH_LINK_SYSTEM: Boom("sk-123")})
    with pytest.raises(FlowError, match="timed out"):
        GraphFlow(llm, graph).run("q")


def test_parse_ids_tolerates_fences_and_prose():
    assert parse_ids('```json\n{"ids": ["a", "b"]}\n```') == ["a", "b"]
    assert parse_ids('Sure! {"ids": ["a"]} Hope that helps.') == ["a"]
    assert parse_ids("nope") == []


def test_default_depth_is_three_and_reaches_the_manager_of_an_affected_services_team(graph):
    assert graph_store.HOPS == 3
    f, llm = flow(graph, '{"ids": ["inc_0721"]}'.replace("inc_0721", _july_outage(graph)))
    f.run("Who manages the team that owns the service affected by the July 2026 dashboard outage?")
    gen_human = [h for s, h in llm.calls if s == prompts.GRAPH_GENERATE_SYSTEM][0]
    assert "Tom Reilly" in gen_human


def _july_outage(graph):
    return next(n for n, d in graph.nodes(data=True) if d.get("type") == "Incident" and "dashboard" in d.get("name", "").lower())
