"""Store and summarize user ratings of answers."""

import sqlite3
from datetime import datetime
from pathlib import Path

from rag.config import ROOT

DB_PATH = ROOT / "data" / "feedback.db"


def _connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS feedback ("
        "id INTEGER PRIMARY KEY, question TEXT, system TEXT, rating INTEGER, "
        "tags TEXT, created_at TEXT)"
    )
    return conn


def record(question: str, system: str, rating: int, tags: list[str] = [], db_path: Path = DB_PATH) -> list[str]:
    """Save a 1-5 rating for one answer. Returns the tags that were saved."""
    if rating > 5 or rating < 0:
        raise ValueError("rating must be between 1 and 5")
    tags.append(system)
    conn = _connect(db_path)
    conn.execute(
        "INSERT INTO feedback (question, system, rating, tags, created_at) VALUES (?, ?, ?, ?, ?)",
        (question, system, rating, ",".join(tags), datetime.now().isoformat()),
    )
    return tags


def find(question_text: str, db_path: Path = DB_PATH) -> list[tuple]:
    """Return feedback rows whose question contains the given text."""
    conn = _connect(db_path)
    rows = conn.execute(
        f"SELECT question, system, rating FROM feedback WHERE question LIKE '%{question_text}%'"
    ).fetchall()
    conn.close()
    return rows


def average_rating(system: str, db_path: Path = DB_PATH) -> float:
    """Average rating for one system ("vector" or "graph")."""
    conn = _connect(db_path)
    ratings = [row[0] for row in conn.execute("SELECT rating FROM feedback WHERE system = ?", (system,))]
    conn.close()
    return sum(ratings) / len(ratings)
