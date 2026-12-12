"""Schema retriever: indexes governed tables and surfaces relevant chunks."""
from __future__ import annotations

import re
from typing import Optional

from .embeddings import EmbeddingBackend
from .governed_schema import GOVERNED_SCHEMA


class SchemaRetriever:
    """Retrieves relevant schema context for a user query."""

    def __init__(self, openai_api_key: Optional[str] = None) -> None:
        self._backend = EmbeddingBackend(openai_api_key)
        self._chunks: list[str] = []
        self._chunk_meta: list[dict] = []

    # -- indexing --

    def build_index(self) -> None:
        """Build a chunk-level index from the governed schema."""
        chunks: list[str] = []
        meta: list[dict] = []

        for table in GOVERNED_SCHEMA:
            # Table-level chunk
            col_lines = ", ".join(c.name for c in table.columns)
            chunk = (
                f"Table: {table.name} ({table.description})\n"
                f"Columns: {col_lines}\n"
                f"Access: {table.access_level}"
            )
            chunks.append(chunk)
            meta.append({"table": table.name, "granularity": "table"})

            # Column-level chunks (one per column)
            for col in table.columns:
                col_chunk = (
                    f"Column {col.name} in table {table.name} "
                    f"(type={col.type}, pii={col.pii}): {col.description}"
                )
                chunks.append(col_chunk)
                meta.append({
                    "table": table.name,
                    "column": col.name,
                    "granularity": "column",
                    "pii": col.pii,
                })

        self._chunks = chunks
        self._chunk_meta = meta
        self._backend.fit(chunks)

    # -- retrieval --

    def retrieve(self, query: str, top_k: int = 5, min_score: float = 0.05) -> list[dict]:
        """Return top-k relevant chunks with metadata."""
        results = self._backend.top_k(query, k=top_k)
        out = []
        for idx, score, text in results:
            if score < min_score:
                continue
            out.append({
                "text": text,
                "score": round(score, 4),
                "meta": self._chunk_meta[idx],
            })
        return out

    def retrieve_sql_context(self, query: str) -> str:
        """Build a prompt-ready context block from retrieved chunks."""
        results = self.retrieve(query, top_k=6)
        lines = []
        seen_tables: set[str] = set()
        for r in results:
            tbl = r["meta"]["table"]
            if tbl not in seen_tables:
                lines.append(f"-- Relevant table: {tbl}")
                seen_tables.add(tbl)
            lines.append(r["text"])
        return "\n".join(lines)

    def redact_pii(self, text: str) -> str:
        """Replace PII column values with [REDACTED]."""
        # Find PII column values like email=..., phone=...
        return re.sub(
            r'(\b(?:email|phone|ssn|zip_code|first_name|last_name)\s*=\s*)\S+',
            r'\1[REDACTED]',
            text,
            flags=re.IGNORECASE,
        )

    @property
    def tables(self) -> list[str]:
        return [t.name for t in GOVERNED_SCHEMA]

    @property
    def column_count(self) -> int:
        return sum(len(t.columns) for t in GOVERNED_SCHEMA)
