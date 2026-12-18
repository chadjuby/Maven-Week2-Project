import json

import pytest

from rag import ingest
from rag.config import Settings
from rag.retrieval import CHUNK_FORMAT, DOC_PREFIX, QUERY_PREFIX, PrefixedEmbeddings
from tests.fakes import FakeEmbeddings

DOC = """# ADR-099: Example

**Status:** Accepted

## Context
Short context text.

## Decision
Use the thing.
"""


def make_settings(model="nomic-embed-text"):
    return Settings(
        llm_base_url="http://x/v1",
        llm_model="m",
        llm_api_key="k",
        embed_base_url="http://y:11434",
        embed_model=model,
    )


def test_chunks_keep_file_name_and_section_heading():
    chunks = ingest.chunk_document("adr_099.md", DOC)
    sections = {c.metadata["section"]: c for c in chunks}
    assert set(sections) == {"ADR-099: Example", "Context", "Decision"}
    assert all(c.metadata["source"] == "adr_099.md" for c in chunks)
    assert all(c.metadata["title"] == "ADR-099: Example" for c in chunks)
    # The text starts with a context header, then the body, with no raw markdown heading.
    assert sections["Decision"].page_content == "ADR-099: Example > Decision\nUse the thing."
    assert "## " not in sections["Context"].page_content


def test_chunk_text_starts_with_title_and_section_header():
    chunks = ingest.chunk_document("adr_099.md", DOC)
    by_section = {c.metadata["section"]: c.page_content for c in chunks}
    assert by_section["Context"].startswith("ADR-099: Example > Context\n")
    # Text before the first section: the section equals the title, so the header is just the title.
    assert by_section["ADR-099: Example"].startswith("ADR-099: Example\n")
    assert "ADR-099: Example > ADR-099: Example" not in by_section["ADR-099: Example"]


def test_missing_title_falls_back_to_the_file_name():
    chunks = ingest.chunk_document("notes_page.md", "## Only section\nBody text.")
    assert chunks[0].page_content == "notes_page > Only section\nBody text."
    assert chunks[0].metadata["source"] == "notes_page.md"


def test_header_words_make_a_chunk_findable_when_its_body_never_names_the_project():
    """Regression: headings used to live only in metadata, so BM25 and embeddings never saw them."""
    from langchain_community.retrievers import BM25Retriever

    project = "# Project: Observability Migration\n\n**Lead:** Dev Patel\n\n## Status\nMostly moved."
    other = "# Project: Payout Ledger Rewrite\n\n**Lead:** Luis Ortega\n\n## Status\nMostly moved."
    fillers = [
        ingest.chunk_document(f"f{i}.md", f"# Filler {i}\n\n## Notes\nNothing relevant here, item {i}.")
        for i in range(6)
    ]  # BM25 gives a term zero weight when it appears in half of a tiny corpus
    chunks = ingest.chunk_document("a.md", project) + ingest.chunk_document("b.md", other)
    chunks += [c for f in fillers for c in f]
    assert not any("Observability" in c.page_content.split("\n", 1)[1] for c in chunks)
    top = BM25Retriever.from_documents(chunks, k=1).invoke("Who leads the Observability Migration?")
    assert top[0].metadata["source"] == "a.md"


def test_text_before_first_section_is_attributed_to_the_title():
    chunks = ingest.chunk_document("adr_099.md", DOC)
    first = chunks[0]
    assert first.metadata["section"] == "ADR-099: Example"
    assert "Accepted" in first.page_content


def test_long_section_splits_and_every_piece_keeps_metadata_and_header():
    text = "# T\n\n## Long\n" + " ".join(f"word{i}" for i in range(1500))
    chunks = ingest.chunk_document("long.md", text)
    assert len(chunks) > 1
    header = "T > Long\n"
    assert all(c.page_content.startswith(header) for c in chunks)
    # The body (without the header) respects the size cap.
    assert all(len(c.page_content) - len(header) <= ingest.CHUNK_SIZE for c in chunks)
    assert all(c.metadata["section"] == "Long" and c.metadata["source"] == "long.md" for c in chunks)


def test_real_corpus_chunks_every_document_and_all_have_headers():
    docs = ingest.load_documents()
    assert len(docs) == 21
    chunks = ingest.chunk_all(docs)
    assert all(c.page_content.startswith(c.metadata["title"]) for c in chunks)
    ledger = [c for c in chunks if c.metadata["source"] == "project_observability_migration.md"]
    assert all("Observability Migration" in c.page_content.split("\n", 1)[0] for c in ledger)
    assert {c.metadata["source"] for c in chunks} == {name for name, _ in docs}
    assert all(c.metadata["section"] for c in chunks)


def test_prefixes_only_go_into_embedding_input(tmp_path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "adr_099.md").write_text(DOC)
    fake = FakeEmbeddings()
    ingest.build_index(
        make_settings(), PrefixedEmbeddings(fake), docs_dir=docs_dir, data_dir=tmp_path / "data"
    )
    assert fake.seen and all(t.startswith(DOC_PREFIX) for t in fake.seen)

    stored = json.loads((tmp_path / "data" / "chunks.json").read_text())
    assert stored and not any(DOC_PREFIX in c["text"] for c in stored)

    PrefixedEmbeddings(fake).embed_query("hello")
    assert fake.seen[-1] == QUERY_PREFIX + "hello"


def test_build_index_writes_metadata(tmp_path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "adr_099.md").write_text(DOC)
    meta = ingest.build_index(
        make_settings("my-model"), FakeEmbeddings(), docs_dir=docs_dir, data_dir=tmp_path / "data"
    )
    assert meta == {"embed_model": "my-model", "documents": 1, "chunks": 3, "chunk_format": CHUNK_FORMAT}
    assert json.loads((tmp_path / "data" / "index_meta.json").read_text()) == meta


def test_embedding_failure_is_a_readable_error_and_leaves_no_index(tmp_path):
    class Broken(FakeEmbeddings):
        def embed_documents(self, texts):
            raise ConnectionError("boom")

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "adr_099.md").write_text(DOC)
    with pytest.raises(ingest.IngestError, match="Ollama"):
        ingest.build_index(make_settings(), Broken(), docs_dir=docs_dir, data_dir=tmp_path / "data")
    assert not (tmp_path / "data" / "index_meta.json").exists()


def test_empty_docs_dir_is_a_readable_error(tmp_path):
    with pytest.raises(ingest.IngestError):
        ingest.load_documents(tmp_path)


def _one_doc_dir(tmp_path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "adr_099.md").write_text(DOC)
    return docs_dir


def test_failed_rebuild_keeps_the_previous_index(tmp_path):
    from rag.retrieval import PrefixedEmbeddings, build_hybrid_retriever, check_index

    class Broken(FakeEmbeddings):
        def embed_documents(self, texts):
            raise ConnectionError("boom")

    docs_dir, data_dir = _one_doc_dir(tmp_path), tmp_path / "data"
    fake = PrefixedEmbeddings(FakeEmbeddings())
    before = ingest.build_index(make_settings(), fake, docs_dir=docs_dir, data_dir=data_dir)
    with pytest.raises(ingest.IngestError, match="left in place"):
        ingest.build_index(make_settings(), Broken(), docs_dir=docs_dir, data_dir=data_dir)
    assert check_index(make_settings(), data_dir) == before  # record and store still agree
    assert build_hybrid_retriever(make_settings(), fake, data_dir).invoke("example")
    assert sorted(p.name for p in data_dir.iterdir()) == ["chroma", "chunks.json", "index_meta.json"]


def test_rebuild_replaces_the_index_and_leaves_no_temporary_folders(tmp_path):
    from rag.retrieval import PrefixedEmbeddings, build_hybrid_retriever, stored_chunk_count

    docs_dir, data_dir = _one_doc_dir(tmp_path), tmp_path / "data"
    fake = PrefixedEmbeddings(FakeEmbeddings())
    for _ in range(2):
        meta = ingest.build_index(make_settings(), fake, docs_dir=docs_dir, data_dir=data_dir)
    assert stored_chunk_count(data_dir) == meta["chunks"] > 0
    assert sorted(p.name for p in data_dir.iterdir()) == ["chroma", "chunks.json", "index_meta.json"]
    # the index was built in a temporary folder and moved: it must still be searchable
    store_hits = build_hybrid_retriever(make_settings(), fake, data_dir).ensemble.retrievers[1].invoke("example")
    assert store_hits
