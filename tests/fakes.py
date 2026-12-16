"""Fake embeddings for tests: deterministic hashed bag of words, records every input."""

import hashlib
import re

from langchain_core.embeddings import Embeddings

DIM = 64


class FakeEmbeddings(Embeddings):
    def __init__(self):
        self.seen: list[str] = []

    @staticmethod
    def _vec(text: str) -> list[float]:
        v = [0.0] * DIM
        for word in re.findall(r"\w+", text.lower()):
            if word in ("search_document", "search_query"):
                continue
            v[int(hashlib.md5(word.encode()).hexdigest(), 16) % DIM] += 1.0
        return v

    def embed_documents(self, texts):
        self.seen.extend(texts)
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        self.seen.append(text)
        return self._vec(text)


class FakeLLM:
    """Scripted chat model. `replies` maps a system prompt to a reply string or an Exception.

    Records every call as (system, human). An unscripted prompt fails the test loudly.
    """

    def __init__(self, replies: dict):
        self.replies = replies
        self.calls: list[tuple[str, str]] = []

    def invoke(self, messages):
        (_, system), (_, human) = messages
        self.calls.append((system, human))
        if system not in self.replies:
            raise AssertionError(f"unexpected LLM call: {system[:60]!r}")
        reply = self.replies[system]
        if isinstance(reply, Exception):
            raise reply
        from langchain_core.messages import AIMessage

        return AIMessage(content=reply)

    def called(self, system: str) -> int:
        return sum(1 for s, _ in self.calls if s == system)


class FakeRetriever:
    def __init__(self, docs):
        self.docs = docs

    def invoke(self, query):
        return self.docs
