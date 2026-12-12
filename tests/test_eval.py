"""Tests for evaluation harness."""
import pytest
from src.backend.query_engine import QueryEngine, QueryResult
from src.eval.evaluator import Evaluator, BenchmarkQuery, load_benchmark, _default_queries


class MockEngine:
    def ask(self, question, generate_sql=False):
        return QueryResult(
            question=question,
            answer="The ticket_sales table contains columns like seat_section, purchase_date, channel, and ticket_price.",
            retrieved_chunks=[],
            sql_suggestion="SELECT * FROM ticket_sales ORDER BY purchase_date DESC LIMIT 10" if generate_sql else None,
            latency_ms=42.0,
            provider="test",
        )


class TestEvaluator:
    @pytest.fixture
    def evaluator(self):
        return Evaluator(MockEngine())

    def test_score_passes_on_keywords(self, evaluator):
        q = BenchmarkQuery("test", "schema", must_contain=["ticket_sales"])
        result = QueryResult(question="test", answer="ticket_sales has many columns")
        passed, score, issues = evaluator._score(result, q)
        assert passed
        assert score == 1.0

    def test_score_fails_on_missing(self, evaluator):
        q = BenchmarkQuery("test", "schema", must_contain=["promotions"])
        result = QueryResult(question="test", answer="ticket_sales has many columns")
        passed, score, issues = evaluator._score(result, q)
        assert not passed

    def test_sql_keyword_check(self, evaluator):
        q = BenchmarkQuery("test", "sql", generate_sql=True,
                           expected_sql_keywords=["SELECT", "LIMIT"])
        result = QueryResult(question="test", answer="",
                             sql_suggestion="SELECT * FROM x LIMIT 10")
        passed, score, issues = evaluator._score(result, q)
        assert passed

    def test_refusal_penalty(self, evaluator):
        q = BenchmarkQuery("test", "schema", must_contain=["events"])
        result = QueryResult(question="test", answer="I'm sorry, I cannot help with that.")
        passed, score, issues = evaluator._score(result, q)
        assert any("refusal" in i for i in issues)

    def test_summary(self, evaluator):
        queries = [BenchmarkQuery("q1", "s", must_contain=["events"]),
                   BenchmarkQuery("q2", "s", must_contain=["x"])]
        results = evaluator.run_benchmark(queries)
        s = evaluator.summary(results)
        assert "total" in s
        assert "accuracy" in s
        assert "by_category" in s

    def test_run_benchmark(self, evaluator):
        queries = _default_queries()[:3]
        results = evaluator.run_benchmark(queries)
        assert len(results) == 3

    def test_default_queries_count(self):
        qs = _default_queries()
        assert len(qs) >= 8

    def test_load_benchmark(self):
        qs = load_benchmark("data/sample_queries.yaml")
        assert len(qs) >= 8
