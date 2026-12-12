"""Shared test fixtures."""
from src.rag_engine.retriever import SchemaRetriever


@pytest.fixture(scope="session")
def retriever():
    r = SchemaRetriever()
    r.build_index()
    return r
