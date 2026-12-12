"""Tests for the query engine (mock-based, no API key required)."""
from __future__ import annotations
from unittest.mock import MagicMock, patch
import pytest
from src.backend.llm import LLMBackend, OpenAIBackend, ClaudeBackend
from src.backend.query_engine import QueryEngine, QueryResult, SYSTEM_PROMPT


class MockBackend(LLMBackend):
    def complete(self, system, user, max_tokens=1024):
        return "Based on the schema, here is my answer."


@pytest.fixture
def mock_engine():
    with patch.object(QueryEngine, "__init__", lambda self, provider="claude": None):
        e = QueryEngine.__new__(QueryEngine)
        e._backend = MockBackend()
        e._provider = "test"
        return e


class TestQueryEngine:
    def test_ask_returns_result(self, mock_engine):
        result = mock_engine.ask("What tables are available?")
        assert isinstance(result, QueryResult)
        assert result.question == "What tables are available?"
        assert len(result.answer) > 0

    def test_ask_latency_positive(self, mock_engine):
        result = mock_engine.ask("List events")
        assert result.latency_ms > 0

    def test_ask_provider_set(self, mock_engine):
        result = mock_engine.ask("Test")
        assert result.provider == "test"

    def test_ask_no_sql_by_default(self, mock_engine):
        result = mock_engine.ask("Test", generate_sql=False)
        assert result.sql_suggestion is None


class TestOpenAIBackend:
    def test_importable(self):
        assert OpenAIBackend is not None

    def test_init(self):
        b = OpenAIBackend.__new__(OpenAIBackend)
        assert b is not None


class TestClaudeBackend:
    def test_importable(self):
        assert ClaudeBackend is not None

    def test_init(self):
        b = ClaudeBackend.__new__(ClaudeBackend)
        assert b is not None


class TestSystemPrompt:
    def test_prompt_not_empty(self):
        assert len(SYSTEM_PROMPT) > 50

    def test_prompt_mentions_pii(self):
        assert "PII" in SYSTEM_PROMPT or "pii" in SYSTEM_PROMPT.lower()

    def test_prompt_mentions_schema(self):
        assert "schema" in SYSTEM_PROMPT.lower()
