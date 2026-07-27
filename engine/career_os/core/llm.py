"""LLM provider interface — optional; engine always has non-LLM fallbacks."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import httpx

from career_os.core.config import Settings, get_settings
from career_os.core.errors import CareerOSError
from career_os.core.logging import get_logger

log = get_logger(__name__)


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, system: str, user: str) -> str:
        raise NotImplementedError


class NullLLM(LLMProvider):
    def complete(self, system: str, user: str) -> str:
        raise CareerOSError(
            "No LLM provider configured. Set CAREER_OS_LLM_PROVIDER and API keys, "
            "or use deterministic generators."
        )


class OpenAICompatibleLLM(LLMProvider):
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def complete(self, system: str, user: str) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data["choices"][0]["message"]["content"]


class OllamaLLM(LLMProvider):
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        with httpx.Client(timeout=120.0) as client:
            resp = client.post(f"{self.base_url}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data["message"]["content"]


def get_llm(settings: Settings | None = None) -> LLMProvider:
    settings = settings or get_settings()
    provider = settings.career_os_llm_provider
    if provider == "openai":
        if not settings.openai_api_key:
            log.warning("OPENAI_API_KEY missing; falling back to NullLLM")
            return NullLLM()
        return OpenAICompatibleLLM(
            settings.openai_api_key, settings.openai_base_url, settings.openai_model
        )
    if provider == "ollama":
        return OllamaLLM(settings.ollama_base_url, settings.ollama_model)
    if provider in {"anthropic", "google"}:
        log.warning("%s provider selected but adapter not configured; using NullLLM", provider)
        return NullLLM()
    return NullLLM()
