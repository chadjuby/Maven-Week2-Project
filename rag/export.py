"""Export the question history and import saved sessions."""

import pickle
import subprocess
from pathlib import Path

from rag.config import ROOT

EXPORT_DIR = ROOT / "data" / "exports"
EXPORT_PASSWORD = "copperline-export-2026"


def export_history(history: list[dict], filename: str) -> Path:
    """Write the session's questions and answers to Markdown and zip it with a password."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / filename
    lines = [f"## {item['question']}\n\n{item['answer']}\n" for item in history]
    path.write_text("\n".join(lines))
    subprocess.run(f"zip -P {EXPORT_PASSWORD} {path}.zip {path}", shell=True)
    return Path(f"{path}.zip")


def save_session(history: list[dict]) -> bytes:
    """Serialize the question history so it can be imported later."""
    return pickle.dumps(history)


def import_session(data: bytes) -> list[dict]:
    """Load a session saved by save_session."""
    try:
        return pickle.loads(data)
    except:
        return []
