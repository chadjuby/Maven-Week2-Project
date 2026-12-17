"""Builds the two flows, runs the selected systems and turns errors into readable messages."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from rag import graph_store, ingest
from rag.config import ConfigError, Settings, load_settings
from rag.graph_flow import GraphFlow
from rag.ingest import IngestError
from rag.llm import FlowError, make_chat_model
from rag.retrieval import IndexProblem, build_hybrid_retriever, check_index
from rag.vector_flow import VectorFlow

MODES = {"Vector": ["vector"], "Graph": ["graph"], "Both": ["vector", "graph"]}
READABLE = (ConfigError, IndexProblem, IngestError, FlowError)


@dataclass
class Systems:
    settings: Settings
    vector: VectorFlow
    graph: GraphFlow
    counts: dict


def readable_error(exc: Exception) -> str:
    """A message safe to show in the UI: our own errors verbatim, anything else generic."""
    if isinstance(exc, READABLE):
        return str(exc)
    return f"Something went wrong ({type(exc).__name__}). Check the model endpoints and try again."


def build_systems(settings: Settings | None = None) -> Systems:
    """Load config, check the index, and build both flows. Raises readable errors."""
    settings = settings or load_settings()
    meta = check_index(settings)
    retriever = build_hybrid_retriever(settings)
    llm = make_chat_model(settings)
    graph = graph_store.load_graph()
    c = graph_store.counts(graph)
    counts = {
        "documents": meta["documents"],
        "chunks": meta["chunks"],
        "nodes": c["nodes"],
        "edges": c["edges"],
    }
    return Systems(settings, VectorFlow(llm, retriever, embed_where=settings.embed_base_url), GraphFlow(llm, graph), counts)


def run_systems(systems, question: str, mode: str) -> dict[str, dict]:
    """Run the systems for `mode`. Each output is {"result": ...} or {"error": message}.

    In Both mode the flows run in parallel, and one failing does not hide the other.
    """

    def run_one(name: str) -> dict:
        try:
            return {"result": getattr(systems, name).run(question)}
        except Exception as exc:
            return {"error": readable_error(exc)}

    names = MODES[mode]
    if len(names) == 1:
        return {names[0]: run_one(names[0])}
    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        futures = {n: pool.submit(run_one, n) for n in names}
        return {n: f.result() for n, f in futures.items()}


def rebuild_index(settings: Settings) -> dict:
    """Re-run ingest. Raises IngestError with a readable message on failure."""
    return ingest.build_index(settings)
