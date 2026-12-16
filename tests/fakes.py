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
