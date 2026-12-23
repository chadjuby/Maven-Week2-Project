"""Embeddings with task prefixes, index loading with the model check, and hybrid retrieval."""

import json
from pathlib import Path

from langchain_chroma import Chroma
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.retrievers import BaseRetriever

from rag.config import ROOT, Settings

DATA_DIR = ROOT / "data"
CHROMA_DIR = DATA_DIR / "chroma"
META_PATH = DATA_DIR / "index_meta.json"
CHUNKS_PATH = DATA_DIR / "chunks.json"
COLLECTION = "copperline_docs"
# Bump when the text that gets indexed changes, so an old index cannot be queried by mistake.
# 1: body text only. 2: body text with a title and section header.
CHUNK_FORMAT = 2

DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "
TOP_K = 5
WEIGHTS = [0.5, 0.5]  # [BM25, vector]


class IndexProblem(Exception):
    """Base class for readable index problems."""


class IndexMissingError(IndexProblem):
    pass


class IndexMismatchError(IndexProblem):
    pass


class PrefixedEmbeddings(Embeddings):
    """Adds nomic-embed-text task prefixes to what is sent for embedding, and nowhere else."""

    def __init__(self, base: Embeddings):
        self.base = base

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.base.embed_documents([DOC_PREFIX + t for t in texts])

    def embed_query(self, text: str) -> list[float]:
        return self.base.embed_query(QUERY_PREFIX + text)


def make_embeddings(settings: Settings) -> Embeddings:
    from langchain_ollama import OllamaEmbeddings

    return PrefixedEmbeddings(
        OllamaEmbeddings(model=settings.embed_model, base_url=settings.embed_base_url)
    )


def chunk_citation(doc: Document) -> str:
    return f"{doc.metadata['source']}#{doc.metadata['section']}"


def read_meta(data_dir: Path = DATA_DIR) -> dict:
    path = data_dir / "index_meta.json"
    if not path.exists():
        raise IndexMissingError("No index found. Run: uv run python -m rag.ingest")
    return json.loads(path.read_text())


def forget_open_stores() -> None:
    """Drop Chroma's per-process cache of open stores.

    Chroma keeps one open connection per folder for the life of the process. After the
    folder is rebuilt or moved (by this process or another), that connection is stale and
    reads or writes fail, or show an empty store. Call this before opening the store.
    """
    from chromadb.api.shared_system_client import SharedSystemClient

    SharedSystemClient.clear_system_cache()


def stored_chunk_count(data_dir: Path = DATA_DIR) -> int:
    """Number of chunks actually stored in Chroma (0 if the store or collection is missing)."""
    chroma_dir = data_dir / "chroma"
    if not chroma_dir.exists():
        return 0
    import chromadb

    forget_open_stores()
    try:
        client = chromadb.PersistentClient(path=str(chroma_dir))
        return client.get_collection(COLLECTION).count()
    except Exception:  # missing collection or unreadable store: treat as empty
        return 0


def check_index(settings: Settings, data_dir: Path = DATA_DIR) -> dict:
    """Return the index metadata, or raise if the index is missing or built with another model."""
    meta = read_meta(data_dir)
    if meta.get("embed_model") != settings.embed_model:
        raise IndexMismatchError(
            f"The index was built with '{meta.get('embed_model')}' but .env names "
            f"'{settings.embed_model}'. Re-run: uv run python -m rag.ingest"
        )
    if meta.get("chunk_format") != CHUNK_FORMAT:
        raise IndexMismatchError(
            "The index was built with an older chunk format. Re-run: uv run python -m rag.ingest"
        )
    stored = stored_chunk_count(data_dir)
    if stored != meta.get("chunks"):
        raise IndexMismatchError(
            f"The vector store holds {stored} chunks but the index record says {meta.get('chunks')}. "
            "Without them, only keyword search works. Re-run: uv run python -m rag.ingest"
        )
    return meta


def load_chunks(data_dir: Path = DATA_DIR) -> list[Document]:
    path = data_dir / "chunks.json"
    if not path.exists():
        raise IndexMissingError("No index found. Run: uv run python -m rag.ingest")
    return [
        Document(page_content=c["text"], metadata=c["metadata"])
        for c in json.loads(path.read_text())
    ]


class HybridRetriever(BaseRetriever):
    """EnsembleRetriever (BM25 + vector) truncated to the top k merged results."""

    ensemble: EnsembleRetriever
    k: int = TOP_K

    def _get_relevant_documents(self, query, *, run_manager=None):
        return self.ensemble.invoke(query)[: self.k]


def build_hybrid_retriever(
    settings: Settings,
    embeddings: Embeddings | None = None,
    data_dir: Path = DATA_DIR,
    k: int = TOP_K,
) -> HybridRetriever:
    """Chroma plus BM25 over the same chunks, combined 0.5 / 0.5, top k.

    `embeddings` is the (prefixed) embedding object; tests pass a fake.
    """
    check_index(settings, data_dir)
    chunks = load_chunks(data_dir)
    embeddings = embeddings or make_embeddings(settings)
    forget_open_stores()
    store = Chroma(
        collection_name=COLLECTION,
        embedding_function=embeddings,
        persist_directory=str(data_dir / "chroma"),
    )
    bm25 = BM25Retriever.from_documents(chunks, k=k)
    vector = store.as_retriever(search_kwargs={"k": k})
    ensemble = EnsembleRetriever(retrievers=[bm25, vector], weights=WEIGHTS)
    return HybridRetriever(ensemble=ensemble, k=k)
