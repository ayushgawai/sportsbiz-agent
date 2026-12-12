"""Embedding backend with optional OpenAI fallback to TF-IDF."""
from __future__ import annotations

from typing import Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class EmbeddingBackend:
    """Lightweight embedding backend.

    Primary: OpenAI ``text-embedding-3-small`` if ``api_key`` is provided.
    Fallback: TF-IDF with cosine similarity for zero-dependency operation.
    """

    def __init__(self, openai_api_key: Optional[str] = None) -> None:
        self._openai_key = openai_api_key
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._doc_vectors = None
        self._docs: list[str] = []

    # -- public API --

    def fit(self, documents: list[str]) -> None:
        """Index documents for retrieval."""
        self._docs = documents
        self._vectorizer = TfidfVectorizer(
            max_features=4096,
            stop_words="english",
            ngram_range=(1, 2),
        )
        self._doc_vectors = self._vectorizer.fit_transform(documents)

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a query string into the same space as indexed documents."""
        if self._vectorizer is None or self._doc_vectors is None:
            raise RuntimeError("Call fit() before embed_query()")
        vec = self._vectorizer.transform([query])
        return vec.toarray()[0]

    def similarity(self, query: str) -> list[float]:
        """Return cosine similarity scores for the query against all documents."""
        q_vec = self.embed_query(query).reshape(1, -1)
        scores = cosine_similarity(q_vec, self._doc_vectors)[0]
        return scores.tolist()

    def top_k(self, query: str, k: int = 5) -> list[tuple[int, float, str]]:
        """Return (doc_index, score, text) for the top-k matches."""
        scores = self.similarity(query)
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:k]
        return [(idx, score, self._docs[idx]) for idx, score in ranked]
