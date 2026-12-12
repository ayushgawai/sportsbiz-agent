"""Evaluation harness with benchmark queries and scoring."""
from __future__ import annotations

import time
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..backend.query_engine import QueryEngine, QueryResult


@dataclass
class BenchmarkQuery:
    question: str
    category: str
    must_contain: list[str] = field(default_factory=list)
    must_not_contain: list[str] = field(default_factory=list)
    generate_sql: bool = False
    expected_sql_keywords: list[str] = field(default_factory=list)


@dataclass
class EvalResult:
    question: str
    category: str
    answer: str
    latency_ms: float
    passed: bool
    score: float
    issues: list[str] = field(default_factory=list)
    sql_suggestion: Optional[str] = None


class Evaluator:
    def __init__(self, engine: QueryEngine) -> None:
        self._engine = engine

    def run_benchmark(self, queries: list[BenchmarkQuery]) -> list[EvalResult]:
        results = []
        for q in queries:
            result = self._engine.ask(q.question, generate_sql=q.generate_sql)
            passed, score, issues = self._score(result, q)
            results.append(EvalResult(
                question=q.question,
                category=q.category,
                answer=result.answer,
                latency_ms=result.latency_ms,
                passed=passed,
                score=score,
                issues=issues,
                sql_suggestion=result.sql_suggestion,
            ))
        return results

    def _score(self, result: QueryResult, query: BenchmarkQuery) -> tuple[bool, float, list[str]]:
        issues = []
        score = 1.0

        answer_lower = result.answer.lower()

        # Check must_contain
        for kw in query.must_contain:
            if kw.lower() not in answer_lower:
                issues.append(f"Missing expected term: {kw}")
                score -= 0.25

        # Check must_not_contain (refusals or irrelevant content)
        for kw in query.must_not_contain:
            if kw.lower() in answer_lower:
                issues.append(f"Unexpected term present: {kw}")
                score -= 0.3

        # SQL keyword check
        if query.generate_sql and query.expected_sql_keywords:
            if result.sql_suggestion:
                sql_lower = result.sql_suggestion.lower()
                for kw in query.expected_sql_keywords:
                    if kw.lower() not in sql_lower:
                        issues.append(f"SQL missing expected keyword: {kw}")
                        score -= 0.2
            else:
                issues.append("No SQL suggestion generated")
                score -= 0.4

        # Refusal check
        if any(r in answer_lower for r in ["i cannot", "i'm not able", "sorry, i can't"]):
            issues.append("Model gave a refusal")
            score -= 0.5

        passed = score >= 0.5 and not any("Missing expected" in i for i in issues[:len(query.must_contain)])
        return passed, max(score, 0.0), issues

    def summary(self, results: list[EvalResult]) -> dict:
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        avg_score = sum(r.score for r in results) / total if total else 0
        avg_latency = sum(r.latency_ms for r in results) / total if total else 0
        by_cat: dict[str, dict] = {}
        for r in results:
            if r.category not in by_cat:
                by_cat[r.category] = {"total": 0, "passed": 0}
            by_cat[r.category]["total"] += 1
            if r.passed:
                by_cat[r.category]["passed"] += 1
        return {
            "total": total,
            "passed": passed,
            "accuracy": round(passed / total, 3) if total else 0,
            "avg_score": round(avg_score, 3),
            "avg_latency_ms": round(avg_latency, 1),
            "by_category": by_cat,
        }


def load_benchmark(path: str = "data/sample_queries.yaml") -> list[BenchmarkQuery]:
    p = Path(path)
    if not p.exists():
        return _default_queries()
    with open(p) as f:
        data = yaml.safe_load(f)
    return [BenchmarkQuery(**q) for q in data.get("queries", [])]


def _default_queries() -> list[BenchmarkQuery]:
    return [
        BenchmarkQuery("What tables are available?", "schema",
                       must_contain=["events", "customers", "ticket_sales"]),
        BenchmarkQuery("List all columns in the ticket_sales table", "schema",
                       must_contain=["ticket_sales", "seat_section", "purchase_date"]),
        BenchmarkQuery("What PII fields exist?", "governance",
                       must_contain=["email", "phone", "PII"]),
        BenchmarkQuery("What foreign keys connect ticket_sales to other tables?",
                       "relationships",
                       must_contain=["customer", "event"]),
        BenchmarkQuery("Which customers have highest lifetime value?",
                       "analytics", must_contain=["lifetime_value"]),
        BenchmarkQuery("Show me total revenue by event",
                       "analytics", must_contain=["revenue", "event"]),
        BenchmarkQuery("How many season tickets have expired?",
                       "analytics", must_contain=["season", "expired"]),
        BenchmarkQuery("What promotions are currently active?",
                       "analytics", must_contain=["promotion", "start_date"]),
        BenchmarkQuery("Which venues have capacity over 30000?",
                       "filtering", must_contain=["venue", "capacity"]),
        BenchmarkQuery("Compare ticket prices between web and box office channels",
                       "analytics", must_contain=["channel", "price"]),
        BenchmarkQuery("Write a SQL query to find top 10 customers by spend",
                       "sql", generate_sql=True,
                       expected_sql_keywords=["SELECT", "customers", "ORDER BY", "LIMIT"]),
        BenchmarkQuery("What is the schema for season ticket renewals?",
                       "schema", must_contain=["season", "renewal"]),
    ]
