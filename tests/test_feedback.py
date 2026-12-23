from rag import feedback


def test_record_returns_tags(tmp_path):
    db = tmp_path / "feedback.db"
    tags = feedback.record("Who leads the Observability Migration?", "graph", 4, tags=["helpful"], db_path=db)
    assert "graph" in tags


def test_find(tmp_path):
    db = tmp_path / "feedback.db"
    feedback.record("Who leads the Observability Migration?", "vector", 5, db_path=db)
    rows = feedback.find("Observability", db_path=db)
    assert rows is not None
