"""Orchestrates retrieval and LLM generation."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional

from ..rag_engine.retriever import SchemaRetriever
from ..rag_engine.governed_schema import get_relationships
from .llm import LLMBackend, get_backend


SYSTEM_PROMPT = """You are a sports ticketing and CRM analytics assistant. You help users query and understand ticketing data.

Rules:
- Only reference tables and columns from the provided schema context
- Never guess table or column names
- When PII fields appear, note they are redacted per governance policy
- Provide SQL when asked, but remind users queries need review before execution
- Be concise and actionable"""


@dataclass
class QueryResult:
    question: str
    answer: str
    retrieved_chunks: list[dict] = field(default_factory=list)
    sql_suggestion: Optional[str] = None
    latency_ms: float = 0.0
    provider: str = "unknown"


class QueryEngine:
    def __init__(self, provider: str = "claude"):
        self._retriever = SchemaRetriever()
        self._retriever.build_index()
        self._backend = get_backend(provider)
        self._provider = provider

    def ask(self, question: str, generate_sql: bool = False) -> QueryResult:
        t0 = time.time()
        ctx = self._retriever.retrieve_sql_context(question)
        chunks = self._retriever.retrieve(question, top_k=6)

        schema_block = self._build_schema_prompt(ctx)
        user_prompt = self._build_user_prompt(question, schema_block, generate_sql)

        answer = self._backend.complete(SYSTEM_PROMPT, user_prompt)

        sql = None
        if generate_sql and "```sql" in answer:
            m = __import__("re").search(r"```sql\s*(.*?)```", answer, __import__("re").DOTALL)
            sql = m.group(1).strip() if m else None

        return QueryResult(
            question=question,
            answer=answer,
            retrieved_chunks=chunks,
            sql_suggestion=sql,
            latency_ms=round((time.time() - t0) * 1000, 1),
            provider=self._provider,
        )

    def _build_schema_prompt(self, ctx: str) -> str:
        return f"""{ctx}

{get_relationships()}"""

    def _build_user_prompt(self, question: str, schema: str, sql: bool) -> str:
        sql_note = "\n\nAlso provide a SQL query suggestion in ```sql``` block if relevant." if sql else ""
        return f"""Schema context:
{schema}

User question: {question}{sql_note}

Answer based only on the schema above. If the question cannot be answered with the provided schema, say so clearly."""
