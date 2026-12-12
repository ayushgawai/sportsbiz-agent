"""Tests for the RAG engine."""
import pytest
from src.rag_engine.retriever import SchemaRetriever
from src.rag_engine.governed_schema import GOVERNED_SCHEMA, get_schema_context


class TestSchemaLoading:
    def test_schema_has_tables(self):
        names = [t.name for t in GOVERNED_SCHEMA]
        for expected in ["events", "venues", "ticket_sales", "customers",
                         "season_tickets", "promotions", "resales"]:
            assert expected in names

    def test_columns_have_pii_tags(self):
        for table in GOVERNED_SCHEMA:
            for col in table.columns:
                assert col.pii in ("NONE", "INTERNAL", "PII")

    def test_pii_columns_tagged(self):
        pii_cols = []
        for t in GOVERNED_SCHEMA:
            for c in t.columns:
                if c.pii in ("PII", "INTERNAL"):
                    pii_cols.append((t.name, c.name))
        assert len(pii_cols) > 0
        customer_pii = [c for t, c in pii_cols if t == "customers"]
        assert "email" in customer_pii
        assert "phone" in customer_pii


class TestRetriever:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.r = SchemaRetriever()
        self.r.build_index()

    def test_build_index_creates_chunks(self):
        assert len(self.r._chunks) > 0

    def test_chunk_count_reasonable(self):
        # 7 tables + ~50 columns ~ 57+ chunks
        assert len(self.r._chunks) >= 30

    def test_retrieve_returns_results(self):
        results = self.r.retrieve("ticket sales", top_k=3)
        assert len(results) > 0
        assert all("score" in r for r in results)
        assert all("text" in r for r in results)

    def test_retrieve_relevant_to_query(self):
        results = self.r.retrieve("customer email", top_k=3)
        assert any("customers" in r["text"].lower() for r in results)

    def test_retrieve_scores_descending(self):
        results = self.r.retrieve("revenue by event", top_k=5)
        scores = [r["score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_retrieve_sql_context(self):
        ctx = self.r.retrieve_sql_context("What tables exist?")
        assert "events" in ctx

    def test_pii_redaction(self):
        text = "customer email is john@test.com and phone is 555-1234"
        redacted = self.r.redact_pii(text)
        assert "john@test.com" not in redacted
        assert "[REDACTED]" in redacted


class TestSchemaContext:
    def test_get_schema_context_contains_tables(self):
        ctx = get_schema_context()
        assert "events" in ctx
        assert "customers" in ctx

    def test_get_schema_context_contains_columns(self):
        ctx = get_schema_context()
        assert "seat_section" in ctx
        assert "lifetime_value" in ctx
