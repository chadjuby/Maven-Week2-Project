import networkx as nx
import pytest

from rag import graph_store as gs


@pytest.fixture(scope="module")
def graph():
    return gs.load_graph()


def types(sub):
    return {sub.nodes[n]["type"] for n in sub.nodes}


def test_graph_loads_with_expected_counts(graph):
    c = gs.counts(graph)
    assert c == {"nodes": 67, "edges": 129, "documents": 21}


def test_two_hop_around_march_incident_has_kafka_and_both_kafka_projects(graph):
    sub = gs.expand(graph, ["inc_0314"], hops=2)
    assert "tool_kafka" in sub
    assert {"proj_ingest_v2", "proj_approval"} <= set(sub.nodes)


def test_expansion_never_includes_documents(graph):
    for seed in ("inc_0314", "marcus_hale", "tool_kafka", "team_payments"):
        sub = gs.expand(graph, [seed], hops=2)
        assert "Document" not in types(sub)


def test_expansion_does_not_pass_through_documents():
    g = nx.MultiDiGraph()
    for node_id, kind in [("a", "Person"), ("b", "Project"), ("d", "Document")]:
        g.add_node(node_id, type=kind, name=node_id)
    g.add_edge("d", "a", key="DESCRIBES", relation="DESCRIBES", doc="x.md")
    g.add_edge("d", "b", key="DESCRIBES", relation="DESCRIBES", doc="x.md")
    sub = gs.expand(g, ["a"], hops=2)
    assert "b" not in sub and "d" not in sub


def test_expansion_follows_edges_in_both_directions(graph):
    # Maya MANAGES Payments (outgoing from Maya); seeding on the team must find her.
    sub = gs.expand(graph, ["team_payments"], hops=1)
    assert "maya_chen" in sub
    assert "svc_payout" in sub


def test_edge_cap_keeps_one_hop_edges_first(graph):
    seed = "inc_0314"
    one_hop = sum(
        1
        for u, v, _ in graph.edges(keys=True)
        if seed in (u, v)
        and not gs._is_document(graph, u)
        and not gs._is_document(graph, v)
    )
    sub = gs.expand(graph, [seed], hops=2, max_edges=one_hop)
    assert sub.number_of_edges() == one_hop
    assert all(seed in (u, v) for u, v in sub.edges())

    smaller = gs.expand(graph, [seed], hops=2, max_edges=2)
    assert smaller.number_of_edges() == 2
    assert all(seed in (u, v) for u, v in smaller.edges())


def test_default_cap_is_150(graph):
    sub = gs.expand(graph, list(n["id"] for n in gs.catalog_nodes(graph)), hops=2)
    assert sub.number_of_edges() <= 150


def test_filter_drops_unknown_document_and_duplicate_ids(graph):
    ids = ["tool_kafka", "made_up", "doc_adr_012", "tool_kafka", 42, "marcus_hale"]
    assert gs.filter_catalog_ids(graph, ids) == ["tool_kafka", "marcus_hale"]


def test_expand_ignores_invalid_seeds(graph):
    sub = gs.expand(graph, ["made_up", "doc_adr_012"])
    assert sub.number_of_nodes() == 0


def test_name_and_alias_fallback(graph):
    assert gs.match_entities(graph, "Who uses postgres?") == ["tool_postgres"]
    assert "inc_0314" in gs.match_entities(graph, "What caused INC-2026-0314?")
    assert "proj_soc2_2026" in gs.match_entities(graph, "Who worked on the last compliance audit?")
    assert gs.match_entities(graph, "What is Copperline's stock price?") == []


def test_name_match_requires_whole_words(graph):
    assert "tool_react" not in gs.match_entities(graph, "Did anyone reactivate the account?")


def test_catalog_has_no_documents_and_one_line_per_node(graph):
    lines = gs.entity_catalog(graph).splitlines()
    assert len(lines) == 46
    assert not any("| Document |" in line for line in lines)
    assert any(line.startswith("tool_postgres | Tool | PostgreSQL | aliases: Postgres") for line in lines)


def test_serialization_has_one_line_per_edge_in_spec_format(graph):
    sub = gs.expand(graph, ["adr_012"], hops=1)
    text = gs.serialize(graph, sub)
    edge_lines = [ln for ln in text.splitlines() if " -" in ln and "-> " in ln]
    assert len(edge_lines) == sub.number_of_edges()
    assert (
        "Person:Marcus Hale -APPROVED-> Decision:ADR-012: PostgreSQL for the payout ledger"
        in edge_lines
    )


def test_serialization_includes_edge_properties(graph):
    sub = gs.expand(graph, ["inc_0314"], hops=1)
    text = gs.serialize(graph, sub)
    assert (
        "Incident:March 2026 payout delay -CAUSED_BY-> Tool:Kafka [detail=consumer group rebalance loop]"
        in text
    )


def test_serialization_adds_node_properties_and_sources(graph):
    sub = gs.expand(graph, ["inc_0314"], hops=1)
    text = gs.serialize(graph, sub)
    assert "March 2026 payout delay: severity=SEV-2" in text
    assert "March 2026 payout delay: date=2026-03-14" in text
    assert "Sources: " in text
    assert "incident_2026_03_14_payout_delay.md" in text


def test_sources_lists_documents_describing_subgraph_nodes(graph):
    # The ADR itself and the architecture review meeting note both describe ADR-012.
    assert gs.source_documents(graph, ["adr_012"]) == [
        "adr_012_postgresql_payout_ledger.md",
        "meeting_2026_02_10_architecture_review.md",
    ]
    assert gs.source_documents(graph, ["tool_kafka"]) == []


def test_three_hops_reach_the_managers_two_hops_miss(graph):
    seeds = [n for n, d in graph.nodes(data=True) if d.get("type") == "Incident" and "dashboard" in d.get("name", "").lower()]
    assert len(seeds) == 1
    assert "tom_reilly" not in gs.expand(graph, seeds, hops=2)
    assert "tom_reilly" in gs.expand(graph, seeds)


def test_cap_keeps_closest_edges_first_at_default_depth(graph):
    seed = "inc_0314"
    touching = sum(
        1
        for u, v, _ in graph.edges(keys=True)
        if seed in (u, v) and not gs._is_document(graph, u) and not gs._is_document(graph, v)
    )
    sub = gs.expand(graph, [seed], max_edges=touching)
    assert sub.number_of_edges() == touching
    assert all(seed in (u, v) for u, v in sub.edges())
