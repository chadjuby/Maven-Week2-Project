import pytest

from rag import ingest
from rag.retrieval import (
    IndexMismatchError,
    IndexMissingError,
    PrefixedEmbeddings,
    build_hybrid_retriever,
    chunk_citation,
    check_index,
)
from tests.fakes import FakeEmbeddings
from tests.test_ingest import make_settings


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("data")
    fake = PrefixedEmbeddings(FakeEmbeddings())
    ingest.build_index(make_settings(), fake, data_dir=data_dir)
    return data_dir, fake


def test_hybrid_retriever_returns_at_most_five(built):
    data_dir, fake = built
    retriever = build_hybrid_retriever(make_settings(), fake, data_dir)
    docs = retriever.invoke("Why did the payout ledger choose PostgreSQL over DynamoDB?")
    assert 0 < len(docs) <= 5


def test_keyword_query_finds_the_right_document(built):
    data_dir, fake = built
    retriever = build_hybrid_retriever(make_settings(), fake, data_dir)
    docs = retriever.invoke("consumer group rebalance loop")
    assert "incident_2026_03_14_payout_delay.md" in {d.metadata["source"] for d in docs}


def test_retrieved_text_and_citations_are_unprefixed(built):
    data_dir, fake = built
    retriever = build_hybrid_retriever(make_settings(), fake, data_dir)
    for d in retriever.invoke("Who manages the Payments team?"):
        assert "search_document" not in d.page_content
        assert chunk_citation(d) == f"{d.metadata['source']}#{d.metadata['section']}"


def test_query_model_mismatch_blocks_retrieval(built):
    data_dir, fake = built
    with pytest.raises(IndexMismatchError, match="Re-run"):
        build_hybrid_retriever(make_settings("other-model"), fake, data_dir)
    with pytest.raises(IndexMismatchError):
        check_index(make_settings("other-model"), data_dir)


def test_missing_index_has_readable_message(tmp_path):
    with pytest.raises(IndexMissingError, match="rag.ingest"):
        build_hybrid_retriever(make_settings(), FakeEmbeddings(), tmp_path)


def test_index_from_an_older_chunk_format_blocks_retrieval(tmp_path):
    import json

    fake = PrefixedEmbeddings(FakeEmbeddings())
    ingest.build_index(make_settings(), fake, data_dir=tmp_path)
    meta_path = tmp_path / "index_meta.json"
    meta = json.loads(meta_path.read_text())
    for old in (1, None):
        if old is None:
            meta.pop("chunk_format")
        else:
            meta["chunk_format"] = old
        meta_path.write_text(json.dumps(meta))
        with pytest.raises(IndexMismatchError, match="older chunk format"):
            build_hybrid_retriever(make_settings(), fake, tmp_path)


def test_empty_vector_store_blocks_retrieval(tmp_path):
    import json
    import shutil

    fake = PrefixedEmbeddings(FakeEmbeddings())
    ingest.build_index(make_settings(), fake, data_dir=tmp_path)
    check_index(make_settings(), tmp_path)  # a healthy index passes
    shutil.rmtree(tmp_path / "chroma")  # the record still says 94 chunks, the store is gone
    with pytest.raises(IndexMismatchError, match="holds 0 chunks"):
        check_index(make_settings(), tmp_path)
    with pytest.raises(IndexMismatchError, match="rag.ingest"):
        build_hybrid_retriever(make_settings(), fake, tmp_path)
    assert json.loads((tmp_path / "index_meta.json").read_text())["chunks"] > 0


def test_store_with_fewer_chunks_than_recorded_blocks_retrieval(tmp_path):
    import json

    fake = PrefixedEmbeddings(FakeEmbeddings())
    ingest.build_index(make_settings(), fake, data_dir=tmp_path)
    meta_path = tmp_path / "index_meta.json"
    meta = json.loads(meta_path.read_text())
    meta["chunks"] += 5
    meta_path.write_text(json.dumps(meta))
    with pytest.raises(IndexMismatchError, match="holds"):
        check_index(make_settings(), tmp_path)
