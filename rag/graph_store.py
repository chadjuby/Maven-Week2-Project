"""Knowledge graph built from corpus/org.yaml: catalog, expansion, serialization."""

import re
from collections import deque
from pathlib import Path

import networkx as nx
import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ORG_PATH = ROOT / "corpus" / "org.yaml"

DOCUMENT = "Document"
DESCRIBES = "DESCRIBES"
MAX_EDGES = 150
HOPS = 3
# Node attributes written as "Node: key=value" lines, in this order.
PROPERTY_KEYS = ("title", "period", "date", "status", "severity", "description")


def load_graph(path: Path | str = DEFAULT_ORG_PATH) -> nx.MultiDiGraph:
    """Build the MultiDiGraph. Edge key is the relation; edges carry relation, doc and properties."""
    data = yaml.safe_load(Path(path).read_text())
    graph = nx.MultiDiGraph()
    for node in data["nodes"]:
        attrs = {k: v for k, v in node.items() if k != "id"}
        graph.add_node(node["id"], **attrs)
    for source, relation, target, props, doc in data["edges"]:
        for end in (source, target):
            if end not in graph:
                raise ValueError(f"Edge references unknown node: {end}")
        graph.add_edge(source, target, key=relation, relation=relation, doc=doc, **(props or {}))
    return graph


def _label(graph: nx.MultiDiGraph, node_id: str) -> str:
    return f"{graph.nodes[node_id]['type']}:{graph.nodes[node_id]['name']}"


def _is_document(graph: nx.MultiDiGraph, node_id: str) -> bool:
    return graph.nodes[node_id]["type"] == DOCUMENT


def catalog_nodes(graph: nx.MultiDiGraph) -> list[dict]:
    """Every non-document node as {id, type, name, aliases}."""
    return [
        {
            "id": node_id,
            "type": attrs["type"],
            "name": attrs["name"],
            "aliases": list(attrs.get("aliases", [])),
        }
        for node_id, attrs in graph.nodes(data=True)
        if attrs["type"] != DOCUMENT
    ]


def entity_catalog(graph: nx.MultiDiGraph) -> str:
    """One line per non-document node: `id | type | name | aliases`."""
    lines = []
    for n in catalog_nodes(graph):
        line = f"{n['id']} | {n['type']} | {n['name']}"
        if n["aliases"]:
            line += " | aliases: " + "; ".join(n["aliases"])
        lines.append(line)
    return "\n".join(lines)


def filter_catalog_ids(graph: nx.MultiDiGraph, ids: list[str]) -> list[str]:
    """Keep ids that are non-document nodes in the catalog, in order, without duplicates."""
    seen: list[str] = []
    for node_id in ids:
        if (
            isinstance(node_id, str)
            and node_id in graph
            and not _is_document(graph, node_id)
            and node_id not in seen
        ):
            seen.append(node_id)
    return seen


def match_entities(graph: nx.MultiDiGraph, text: str) -> list[str]:
    """Case-insensitive whole-word match of node names and aliases in the text."""
    found = []
    for n in catalog_nodes(graph):
        for name in [n["name"], *n["aliases"]]:
            pattern = r"(?<!\w)" + re.escape(name) + r"(?!\w)"
            if re.search(pattern, text, flags=re.IGNORECASE):
                found.append(n["id"])
                break
    return found


def expand(
    graph: nx.MultiDiGraph,
    seed_ids: list[str],
    hops: int = HOPS,
    max_edges: int = MAX_EDGES,
) -> nx.MultiDiGraph:
    """Subgraph of every node within `hops` of the seeds, following edges in both directions.

    Document nodes are never entered, so they cannot connect unrelated parts of the graph.
    Edges are ranked by distance from the seeds (an edge touching a seed is hop 1, and so on).
    When the result exceeds `max_edges`, the closest edges are kept first.
    """
    seeds = filter_catalog_ids(graph, seed_ids)
    dist = {s: 0 for s in seeds}
    queue = deque(seeds)
    while queue:
        node = queue.popleft()
        if dist[node] >= hops:
            continue
        for neighbor in (*graph.successors(node), *graph.predecessors(node)):
            if neighbor not in dist and not _is_document(graph, neighbor):
                dist[neighbor] = dist[node] + 1
                queue.append(neighbor)

    ranked = []
    for u, v, key, data in graph.edges(keys=True, data=True):
        if u in dist and v in dist:
            ranked.append((min(dist[u], dist[v]) + 1, u, key, v, data))
    ranked.sort(key=lambda e: (e[0], e[1], e[2], e[3]))

    sub = nx.MultiDiGraph()
    for _, u, key, v, data in ranked[:max_edges]:
        for end in (u, v):
            if end not in sub:
                sub.add_node(end, **graph.nodes[end])
        sub.add_edge(u, v, key=key, **data)
    for seed in seeds:  # keep seeds visible even if they have no edges
        if seed not in sub:
            sub.add_node(seed, **graph.nodes[seed])
    return sub


def source_documents(graph: nx.MultiDiGraph, node_ids) -> list[str]:
    """File names of the documents that DESCRIBE any of the given nodes."""
    wanted = set(node_ids)
    docs = {
        graph.nodes[u]["name"]
        for u, v, key in graph.edges(keys=True)
        if key == DESCRIBES and v in wanted
    }
    return sorted(docs)


def serialize(graph: nx.MultiDiGraph, sub: nx.MultiDiGraph) -> str:
    """Edge lines, then node property lines, then the source documents.

    `graph` is the full graph, used to find the documents that describe the subgraph's nodes.
    """
    edge_lines = []
    for u, v, key, data in sub.edges(keys=True, data=True):
        props = {k: val for k, val in data.items() if k not in ("relation", "doc")}
        line = f"{_label(sub, u)} -{key}-> {_label(sub, v)}"
        if props:
            line += " [" + ", ".join(f"{k}={val}" for k, val in props.items()) + "]"
        edge_lines.append(line)
    edge_lines.sort()

    node_lines = []
    for node_id in sorted(sub.nodes, key=lambda n: _label(sub, n)):
        attrs = sub.nodes[node_id]
        for key in PROPERTY_KEYS:
            if key in attrs:
                node_lines.append(f"{attrs['name']}: {key}={attrs[key]}")

    sources = source_documents(graph, sub.nodes)
    parts = ["\n".join(edge_lines)]
    if node_lines:
        parts.append("\n".join(node_lines))
    if sources:
        parts.append("Sources: " + ", ".join(sources))
    return "\n\n".join(p for p in parts if p)


def counts(graph: nx.MultiDiGraph) -> dict[str, int]:
    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "documents": sum(1 for n in graph if _is_document(graph, n)),
    }
