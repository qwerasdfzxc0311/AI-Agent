"""Provider-neutral chat adapter for local and explicitly configured model endpoints."""
from __future__ import annotations
import os
from dotenv import load_dotenv

load_dotenv()
from dataclasses import dataclass
from typing import Any

@dataclass(frozen=True)
class ModelConfig:
    base_url: str
    model: str
    api_key: str
    timeout_seconds: float = 90.0
    provider: str = "ollama"

    @classmethod
    def from_env(cls) -> "ModelConfig":
        provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
        if provider == "ollama":
            return cls(
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
                model=os.getenv("OLLAMA_MODEL", "llama3.2"),
                api_key=os.getenv("OLLAMA_API_KEY", "ollama"),
                timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "90")),
                provider=provider,
            )
        base_url = os.getenv("LLM_BASE_URL", "").strip()
        model = os.getenv("LLM_MODEL", "").strip()
        api_key = os.getenv("LLM_API_KEY", "").strip()
        if not base_url or not model or not api_key:
            raise ValueError("Non-Ollama providers require LLM_BASE_URL, LLM_MODEL and LLM_API_KEY")
        return cls(base_url, model, api_key,
                   float(os.getenv("LLM_TIMEOUT_SECONDS", "90")), provider)

class ChatModel:
    """Minimal OpenAI-compatible client. It does not execute tool calls itself."""
    def __init__(self, config: ModelConfig | None = None):
        self.config = config or ModelConfig.from_env()
        from openai import OpenAI
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout_seconds,
        )

    def complete(self, messages: list[dict[str, Any]], temperature: float = 0.2) -> str:
        response = self.client.chat.completions.create(
            model=self.config.model, messages=messages, temperature=temperature,
        )
        return response.choices[0].message.content or ""
