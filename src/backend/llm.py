"""LLM backend abstraction: Claude and OpenAI."""
from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import Optional


class LLMBackend(ABC):
    @abstractmethod
    def complete(self, system: str, user: str, max_tokens: int = 1024) -> str:
        ...


class OpenAIBackend(LLMBackend):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        from openai import OpenAI
        self._client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self._model = model

    def complete(self, system: str, user: str, max_tokens: int = 1024) -> str:
        resp = self._client.chat.completions.create(
            model=self._model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return resp.choices[0].message.content or ""


class ClaudeBackend(LLMBackend):
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-5"):
        import anthropic
        self._client = anthropic.Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        self._model = model

    def complete(self, system: str, user: str, max_tokens: int = 1024) -> str:
        resp = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return resp.content[0].text


def get_backend(provider: str = "claude") -> LLMBackend:
    providers = {
        "claude": ClaudeBackend,
        "openai": OpenAIBackend,
    }
    cls = providers.get(provider)
    if cls is None:
        raise ValueError(f"Unknown provider: {provider}")
    return cls()
