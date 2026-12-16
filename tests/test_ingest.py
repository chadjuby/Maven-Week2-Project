import json

import pytest

from rag import ingest
from rag.config import Settings
from rag.retrieval import DOC_PREFIX, QUERY_PREFIX, PrefixedEmbeddings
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
    assert sections["Decision"].page_content == "Use the thing."
    # Headings are metadata, not repeated in the text.
    assert "## " not in sections["Context"].page_content


def test_text_before_first_section_is_attributed_to_the_title():
    chunks = ingest.chunk_document("adr_099.md", DOC)
    first = chunks[0]
    assert first.metadata["section"] == "ADR-099: Example"
    assert "Accepted" in first.page_content


def test_long_section_splits_and_every_piece_keeps_metadata():
    text = "# T\n\n## Long\n" + " ".join(f"word{i}" for i in range(1500))
    chunks = ingest.chunk_document("long.md", text)
    assert len(chunks) > 1
    assert all(len(c.page_content) <= ingest.CHUNK_SIZE for c in chunks)
    assert all(c.metadata["section"] == "Long" and c.metadata["source"] == "long.md" for c in chunks)


def test_real_corpus_chunks_every_document():
    docs = ingest.load_documents()
    assert len(docs) == 21
    chunks = ingest.chunk_all(docs)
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
    assert meta == {"embed_model": "my-model", "documents": 1, "chunks": 3}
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
