"""Documents -> chunks -> Chroma, plus the graph counts. CLI: uv run python -m rag.ingest"""

import json
import shutil
import sys
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from rag import graph_store
from rag.config import ROOT, ConfigError, Settings, load_settings
from rag.retrieval import CHUNK_FORMAT, COLLECTION, DATA_DIR, forget_open_stores, make_embeddings

DOCS_DIR = ROOT / "corpus" / "docs"
# About 4 characters per token: 500 tokens ~ 2000 characters, 50 tokens ~ 200 characters.
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 200


class IngestError(Exception):
    """Raised with a readable message when ingest cannot finish."""


def load_documents(docs_dir: Path = DOCS_DIR) -> list[tuple[str, str]]:
    """(file name, text) for every Markdown document."""
    files = sorted(docs_dir.glob("*.md"))
    if not files:
        raise IngestError(f"No Markdown documents found in {docs_dir}.")
    return [(f.name, f.read_text()) for f in files]


def context_header(title: str, section: str) -> str:
    """Title and section, e.g. `Project: Observability Migration > Problem`."""
    return title if section == title else f"{title} > {section}"


def chunk_document(name: str, text: str) -> list[Document]:
    """Split on # and ## headings, then to at most CHUNK_SIZE characters with overlap.

    Every chunk keeps `source` (file name) and `section` (the ## heading, or the # title
    for text before the first ##) as metadata, and its text starts with a context header
    (document title and section) so that embeddings and BM25 can see what the chunk is about.
    """
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "title"), ("##", "section")], strip_headers=True
    )
    size_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = []
    for piece in header_splitter.split_text(text):
        title = piece.metadata.get("title") or Path(name).stem
        section = piece.metadata.get("section") or title
        header = context_header(title, section)
        for part in size_splitter.split_text(piece.page_content):
            chunks.append(
                Document(
                    page_content=f"{header}\n{part}",
                    metadata={"source": name, "section": section, "title": title},
                )
            )
    return chunks


def chunk_all(docs: list[tuple[str, str]]) -> list[Document]:
    return [c for name, text in docs for c in chunk_document(name, text)]


def build_index(
    settings: Settings,
    embeddings: Embeddings | None = None,
    docs_dir: Path = DOCS_DIR,
    data_dir: Path = DATA_DIR,
) -> dict:
    """Rebuild the vector index from scratch and return the metadata that was stored."""
    docs = load_documents(docs_dir)
    chunks = chunk_all(docs)
    embeddings = embeddings or make_embeddings(settings)

    chroma_dir = data_dir / "chroma"
    building_dir = data_dir / "chroma.building"
    data_dir.mkdir(parents=True, exist_ok=True)
    # Build beside the live index and swap at the end, so a failed or interrupted rebuild
    # leaves the previous index (and its metadata) in place.
    shutil.rmtree(building_dir, ignore_errors=True)
    forget_open_stores()

    try:
        Chroma.from_documents(
            chunks,
            embeddings,
            collection_name=COLLECTION,
            persist_directory=str(building_dir),
        )
    except Exception as exc:  # network and model errors vary by backend
        shutil.rmtree(building_dir, ignore_errors=True)
        raise IngestError(
            f"Could not embed the documents with '{settings.embed_model}' at "
            f"{settings.embed_base_url}: {type(exc).__name__}. "
            "Check that the Ollama server is running and has the model pulled. "
            "The previous index, if there was one, was left in place."
        ) from exc

    replaced_dir = data_dir / "chroma.replaced"
    shutil.rmtree(replaced_dir, ignore_errors=True)
    if chroma_dir.exists():
        chroma_dir.rename(replaced_dir)
    building_dir.rename(chroma_dir)
    shutil.rmtree(replaced_dir, ignore_errors=True)
    forget_open_stores()  # the folder moved; any cached connection to it is stale

    (data_dir / "chunks.json").write_text(
        json.dumps(
            [{"text": c.page_content, "metadata": c.metadata} for c in chunks], indent=1
        )
    )
    meta = {
        "embed_model": settings.embed_model,
        "documents": len(docs),
        "chunks": len(chunks),
        "chunk_format": CHUNK_FORMAT,
    }
    (data_dir / "index_meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def main() -> int:
    try:
        settings = load_settings()
        graph = graph_store.load_graph()
        meta = build_index(settings)
    except (ConfigError, IngestError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    c = graph_store.counts(graph)
    print(f"Vector index: {meta['documents']} documents, {meta['chunks']} chunks "
          f"(embedding model {meta['embed_model']})")
    print(f"Graph: {c['nodes']} nodes, {c['edges']} edges "
          f"({c['documents']} document nodes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
