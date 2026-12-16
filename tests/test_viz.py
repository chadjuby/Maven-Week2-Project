import networkx as nx

from rag import graph_store
from rag.viz import LINKED_SIZE, NODE_SIZE, TYPE_COLORS, subgraph_figure

G = graph_store.load_graph()


def node_traces(fig):
    return {t.name: t for t in fig.data if t.name not in ("edges", "relationships")}


def test_one_trace_per_node_type_with_its_color():
    sub = graph_store.expand(G, ["inc_0314"])
    fig = subgraph_figure(sub, ["inc_0314"])
    traces = node_traces(fig)
    assert set(traces) == {sub.nodes[n]["type"] for n in sub.nodes}
    for name, t in traces.items():
        assert t.marker.color == TYPE_COLORS[name]


def test_linked_entities_are_drawn_larger():
    sub = graph_store.expand(G, ["inc_0314"])
    traces = node_traces(subgraph_figure(sub, ["inc_0314"]))
    sizes = {
        name: dict(zip(t.text, t.marker.size)) for name, t in traces.items()
    }
    assert sizes["Incident"]["March 2026 payout delay"] == LINKED_SIZE
    others = [s for by_name in sizes.values() for n, s in by_name.items() if n != "March 2026 payout delay"]
    assert others and set(others) == {NODE_SIZE}


def test_one_hover_point_per_edge_with_direction():
    sub = graph_store.expand(G, ["inc_0314"])
    fig = subgraph_figure(sub, ["inc_0314"])
    rel = [t for t in fig.data if t.name == "relationships"][0]
    assert len(rel.hovertext) == sub.number_of_edges()
    assert "March 2026 payout delay -CAUSED_BY-> Kafka" in rel.hovertext


def test_layout_is_deterministic():
    sub = graph_store.expand(G, ["inc_0314"])
    a, b = subgraph_figure(sub, ["inc_0314"]), subgraph_figure(sub, ["inc_0314"])
    assert list(a.data[2].x) == list(b.data[2].x)


def test_empty_subgraph_does_not_crash():
    fig = subgraph_figure(nx.MultiDiGraph(), [])
    assert fig.layout.annotations[0].text == "No subgraph to draw"
