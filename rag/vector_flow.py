"""LangGraph flow for vector RAG: retrieve -> check_relevance -> generate | refuse."""

import time
from typing import TypedDict

from langchain_core.documents import Document
from langgraph.graph import END, START, StateGraph

from rag import prompts
from rag.llm import call_llm, embedding_error, is_yes, split_citations
from rag.retrieval import chunk_citation


class VectorState(TypedDict, total=False):
    question: str
    passages: list[Document]
    relevant: bool
    answer: str
    refused: bool
    trace: list[str]


def format_passages(passages: list[Document]) -> str:
    return "\n\n".join(f"[{chunk_citation(p)}]\n{p.page_content}" for p in passages)


class VectorFlow:
    def __init__(self, llm, retriever, embed_where: str = "the embedding server"):
        self.llm = llm
        self.retriever = retriever
        self.embed_where = embed_where
        self.app = self._build()

    def _build(self):
        def retrieve(state: VectorState) -> VectorState:
            try:
                passages = self.retriever.invoke(state["question"])
            except Exception as exc:
                raise embedding_error(exc, self.embed_where) from None
            return {"passages": passages, "trace": state["trace"] + ["retrieve"]}

        def check_relevance(state: VectorState) -> VectorState:
            reply = call_llm(
                self.llm,
                prompts.VECTOR_RELEVANCE_SYSTEM,
                prompts.VECTOR_RELEVANCE_HUMAN.format(
                    context=format_passages(state["passages"]), question=state["question"]
                ),
            )
            return {"relevant": is_yes(reply), "trace": state["trace"] + ["check_relevance"]}

        def generate(state: VectorState) -> VectorState:
            answer = call_llm(
                self.llm,
                prompts.VECTOR_GENERATE_SYSTEM,
                prompts.VECTOR_GENERATE_HUMAN.format(
                    context=format_passages(state["passages"]), question=state["question"]
                ),
            )
            return {"answer": answer, "refused": False, "trace": state["trace"] + ["generate"]}

        def refuse(state: VectorState) -> VectorState:
            return {
                "answer": prompts.REFUSE_VECTOR,
                "refused": True,
                "trace": state["trace"] + ["refuse"],
            }

        graph = StateGraph(VectorState)
        graph.add_node("retrieve", retrieve)
        graph.add_node("check_relevance", check_relevance)
        graph.add_node("generate", generate)
        graph.add_node("refuse", refuse)
        graph.add_edge(START, "retrieve")
        graph.add_edge("retrieve", "check_relevance")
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
        passages = state["passages"]
        if state["refused"]:
            citations, unverified = [], []
        else:
            valid = {chunk_citation(p) for p in passages}
            citations, unverified = split_citations(state["answer"], valid)
        return {
            "system": "vector",
            "question": question,
            "answer": state["answer"],
            "refused": state["refused"],
            "citations": citations,
            "unverified_citations": unverified,
            "retrieved": {
                "passages": [
                    {"citation": chunk_citation(p), "text": p.page_content} for p in passages
                ]
            },
            "trace": state["trace"],
            "latency": time.perf_counter() - start,
        }
