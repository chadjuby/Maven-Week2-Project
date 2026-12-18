"""LangGraph flow for GraphRAG:
link_entities -> expand -> check_relevance -> generate | refuse."""

import json
import re
import time
from typing import TypedDict

import networkx as nx
from langgraph.graph import END, START, StateGraph

from rag import graph_store, prompts
from rag.llm import call_llm, is_yes, split_citations


class GraphState(TypedDict, total=False):
    question: str
    linked_ids: list[str]
    link_method: str
    subgraph: nx.MultiDiGraph
    context: str
    relevant: bool
    answer: str
    refused: bool
    trace: list[str]


def parse_ids(reply: str) -> list[str]:
    """Pull {"ids": [...]} out of a model reply. Anything malformed gives an empty list."""
    match = re.search(r"\{.*\}", reply, flags=re.DOTALL)
    if not match:
        return []
    try:
        ids = json.loads(match.group(0)).get("ids", [])
    except (json.JSONDecodeError, AttributeError):
        return []
    return ids if isinstance(ids, list) else []


class GraphFlow:
    def __init__(self, llm, graph: nx.MultiDiGraph, hops: int = graph_store.HOPS, max_edges: int = graph_store.MAX_EDGES):
        self.llm = llm
        self.graph = graph
        self.hops = hops
        self.max_edges = max_edges
        self.catalog = graph_store.entity_catalog(graph)
        self.app = self._build()

    def _build(self):
        def link_entities(state: GraphState) -> GraphState:
            reply = call_llm(
                self.llm,
                prompts.GRAPH_LINK_SYSTEM,
                prompts.GRAPH_LINK_HUMAN.format(catalog=self.catalog, question=state["question"]),
            )
            ids = graph_store.filter_catalog_ids(self.graph, parse_ids(reply))
            method = "llm"
            if not ids:
                ids = graph_store.match_entities(self.graph, state["question"])
                method = "name_match" if ids else "none"
            return {
                "linked_ids": ids,
                "link_method": method,
                "trace": state["trace"] + ["link_entities"],
            }

        def expand(state: GraphState) -> GraphState:
            sub = graph_store.expand(
                self.graph, state["linked_ids"], hops=self.hops, max_edges=self.max_edges
            )
            context = graph_store.serialize(self.graph, sub)
            return {"subgraph": sub, "context": context, "trace": state["trace"] + ["expand"]}

        def check_relevance(state: GraphState) -> GraphState:
            reply = call_llm(
                self.llm,
                prompts.GRAPH_RELEVANCE_SYSTEM,
                prompts.GRAPH_RELEVANCE_HUMAN.format(
                    context=state["context"], question=state["question"]
                ),
            )
            return {"relevant": is_yes(reply), "trace": state["trace"] + ["check_relevance"]}

        def generate(state: GraphState) -> GraphState:
            answer = call_llm(
                self.llm,
                prompts.GRAPH_GENERATE_SYSTEM,
                prompts.GRAPH_GENERATE_HUMAN.format(
                    context=state["context"], question=state["question"]
                ),
            )
            return {"answer": answer, "refused": False, "trace": state["trace"] + ["generate"]}

        def refuse(state: GraphState) -> GraphState:
            return {
                "answer": prompts.REFUSE_GRAPH,
                "refused": True,
                "trace": state["trace"] + ["refuse"],
            }

        graph = StateGraph(GraphState)
        graph.add_node("link_entities", link_entities)
        graph.add_node("expand", expand)
        graph.add_node("check_relevance", check_relevance)
        graph.add_node("generate", generate)
        graph.add_node("refuse", refuse)
        graph.add_edge(START, "link_entities")
        graph.add_conditional_edges(
            "link_entities",
            lambda s: "expand" if s["linked_ids"] else "refuse",
            {"expand": "expand", "refuse": "refuse"},
        )
        graph.add_edge("expand", "check_relevance")
        graph.add_conditional_edges(
            "check_relevance",
            lambda s: "generate" if s["relevant"] else "refuse",
            {"generate": "generate", "refuse": "refuse"},
        )
        graph.add_edge("generate", END)
        graph.add_edge("refuse", END)
        return graph.compile()

    def run(self, question: str) -> dict:
        """Answer one question. Raises FlowError (readable) if the model fails."""
        start = time.perf_counter()
        state = self.app.invoke({"question": question, "trace": []})
        sub = state.get("subgraph")
        linked = state["linked_ids"]
        if state["refused"]:
            citations, unverified = [], []
        else:
            valid = {sub.nodes[n]["name"] for n in sub.nodes}
            valid |= set(graph_store.source_documents(self.graph, sub.nodes))
            citations, unverified = split_citations(state["answer"], valid)
        return {
            "system": "graph",
            "question": question,
            "answer": state["answer"],
            "refused": state["refused"],
            "citations": citations,
            "unverified_citations": unverified,
            "retrieved": {
                "linked_ids": linked,
                "linked_entities": [self.graph.nodes[i]["name"] for i in linked],
                "link_method": state["link_method"],
                "context": state.get("context", ""),
                "subgraph": sub,
            },
            "trace": state["trace"],
            "latency": time.perf_counter() - start,
        }
