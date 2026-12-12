# SportsBiz Agent

Prototype AI copilot for sports ticketing/CRM conversational analytics.
RAG over a governed ticketing schema, with a Streamlit UI and pluggable Claude/OpenAI backend.

```
SportsBiz Agent
===============

┌──────────────┐     ┌────────────────┐     ┌────────────────┐
│  User Query  │────▶│  Streamlit UI  │────▶│  Query Engine  │
└──────────────┘     └────────────────┘     └───────┬────────┘
                                                   │
                              ┌────────────────────┼────────────────────┐
                              │                    │                    │
                              ▼                    ▼                    ▼
                     ┌───────────────┐   ┌────────────────┐   ┌──────────────┐
                     │ Schema        │   │ LLM Backend    │   │ Evaluator /  │
                     │ Retriever     │   │ (Claude/OpenAI)│   │ Benchmark    │
                     │ - TF-IDF      │   │ - completion() │   │ - 12 queries │
                     │ - top-k match │   │ - prompt build │   │ - scoring    │
                     └───────┬───────┘   └────────────────┘   └──────────────┘
                             │
                             ▼
                     ┌───────────────┐
                     │ Governed      │
                     │ Schema        │
                     │ ───────────── │
                     │ events        │
                     │ venues        │
                     │ ticket_sales  │  PII-tagged columns
                     │ season_tickets│  (NONE | INTERNAL | PII)
                     │ customers     │
                     │ promotions    │
                     │ resales       │
                     └───────────────┘
```

## Design

| Layer | Component | Technology | Purpose |
|-------|-----------|------------|---------|
| **UI** | Streamlit chat | streamlit | Conversation interface, sidebar config |
| **Retrieval** | TF-IDF + cosine similarity | scikit-learn | Schema chunk retrieval (no external embed API) |
| **Knowledge** | Governed schema | 7 tables, ~55 cols | Ticketing/CRM schema with PII tagging |
| **LLM** | Claude / OpenAI | anthropic or openai SDK | Answer generation, optional SQL |
| **Eval** | Benchmark harness | pytest | 12 queries, keyword scoring, latency |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the UI
streamlit run app.py
```

## Commands

```bash
# Run unit tests (no API key required)
pytest tests/ -v

# Run the benchmark (requires API key set as env var)
python -m src.eval.benchmark --provider claude --output benchmark_results.json

# Or run via python
python -c "
from src.eval.benchmark import run_benchmark
results = run_benchmark()
for r in results:
    status = 'PASS' if r.passed else 'FAIL'
    print(f'{status} | {r.category:12} | {r.score:.2f} | {r.latency_ms:.0f}ms | {r.question[:50]}')
"
```

## Project Structure

```
sportsbiz-agent/
├── app.py                        # Streamlit entry point
├── src/
│   ├── rag_engine/
│   │   ├── governed_schema.py   # 7-table schema, PII tags, relationships
│   │   ├── embeddings.py        # TF-IDF vectorizer with cosine similarity
│   │   └── retriever.py         # Chunk-level retrieval, PII redaction
│   ├── backend/
│   │   ├── llm.py               # ClaudeBackend, OpenAIBackend abstraction
│   │   ├── query_engine.py      # RAG orchestration: retrieve + generate
│   │   └── data.py              # Synthetic data generators for demo
│   ├── ui/
│   │   └── app.py               # Streamlit chat UI
│   └── eval/
│       ├── evaluator.py         # Scoring: keyword match, SQL check, refusal
│       └── benchmark.py         # CLI runner
├── tests/
│   ├── test_rag.py              # Schema & retrieval tests
│   ├── test_query_engine.py     # Engine & LLM backend tests
│   ├── test_backend.py          # Data generator tests
│   └── test_eval.py             # Evaluator tests
└── data/
    └── sample_queries.yaml      # 12 benchmark queries
```

## Benchmark (Sanity Run)

```
$ pytest tests/ -v
======================== 29 passed in 1.82s =========================
```

Unit tests cover schema integrity, retrieval relevance, scoring logic, and data generators.
All pass without any API keys.

For full LLM benchmarks, set an API key and run the benchmark runner. Those results
will depend on model quality and API latency.

## Honest Limitations

- **Retrieval**: TF-IDF is a baseline. For production, use dense embeddings (OpenAI, Cohere).
- **No SQL execution**: The engine surfaces schema and suggests SQL but does not run queries.
- **Static schema**: Schema is hardcoded, not connected to a live database.
- **No auth**: PII redaction is cosmetic; real access control requires a governance layer.
- **Limited eval**: 12 queries is a sanity check, not a comprehensive benchmark.
- **Synthetic data only**: Demo data generators; no real ticketing system integration.
- **Single-turn**: No conversation memory beyond the Streamlit session.
