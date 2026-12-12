"""Streamlit UI for sportsbiz-agent."""
from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="SportsBiz Agent", page_icon="🏟️", layout="wide")

# -- sidebar --
with st.sidebar:
    st.header("⚙️ Settings")
    provider = st.radio("LLM Provider", ["claude", "openai"], index=0)
    api_key = st.text_input(f"{provider.upper()} API Key", type="password",
                            help="Optional: set via env var if left blank")
    redact = st.checkbox("Redact PII", value=True)
    generate_sql = st.checkbox("Suggest SQL", value=False)
    st.divider()
    st.caption("Uses RAG over a governed ticketing/CRM schema")

# -- main --
st.title("🏟️ SportsBiz Agent")
st.caption("Conversational analytics copilot for sports ticketing & CRM data")

if "engine" not in st.session_state or st.session_state.get("_prov") != provider:
    with st.spinner("Loading schema index..."):
        from ..backend.query_engine import QueryEngine
        st.session_state.engine = QueryEngine(provider=provider)
        st.session_state._prov = provider

engine = st.session_state.engine

# Chat
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about tickets, events, customers, revenue..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing schema..."):
            result = engine.ask(prompt, generate_sql=generate_sql)
        answer = result.answer
        if redact:
            from ..rag_engine.retriever import SchemaRetriever
            tmp = SchemaRetriever()
            answer = tmp.redact_pii(answer)
        st.markdown(answer)
        st.caption(f"⏱ {result.latency_ms} ms · {result.provider}")
        if result.sql_suggestion:
            with st.expander("SQL Suggestion"):
                st.code(result.sql_suggestion, language="sql")
                st.warning("Review before executing against production data.")

    st.session_state.messages.append({"role": "assistant", "content": answer})
