"""Client LLM unique : Ollama en local ou toute API compatible OpenAI."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, cast

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


@dataclass
class LLMConfig:
    base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"))
    api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", "ollama"))
    model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen2.5:3b"))
    temperature: float = field(default_factory=lambda: float(os.getenv("LLM_TEMPERATURE", "0")))
    max_tokens: int = field(default_factory=lambda: int(os.getenv("LLM_MAX_TOKENS", "512")))
    timeout: float = field(default_factory=lambda: float(os.getenv("LLM_TIMEOUT", "120")))

    @property
    def is_local(self) -> bool:
        """Vrai si la requête ne sort pas de la machine."""
        return "localhost" in self.base_url or "127.0.0.1" in self.base_url


class LLMClient:
    """Enveloppe minimale autour du SDK openai. Une méthode : chat()."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        self.config = config or LLMConfig()
        self._client = OpenAI(base_url=self.config.base_url, api_key=self.config.api_key, timeout=self.config.timeout)
        self.last_latency_s: float = 0.0
        self.last_usage: dict[str, int] = {}

    def chat(
        self,
        system: str,
        user: str,
        *,
        json_mode: bool = False,
        json_schema: dict[str, Any] | None = None,
        json_schema_name: str = "response",
    ) -> str:
        """Envoie une requête et renvoie son contenu textuel."""
        if json_schema is not None:
            extra = {
                "response_format": {
                    "type": "json_schema",
                    "json_schema": {"name": json_schema_name, "schema": json_schema},
                }
            }
        else:
            extra = {"response_format": {"type": "json_object"}} if json_mode else {}
        t0 = time.perf_counter()
        completions = cast(Any, self._client.chat.completions)
        resp = completions.create(
            model=self.config.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            **extra,
        )
        self.last_latency_s = time.perf_counter() - t0
        u = resp.usage
        self.last_usage = {
            "prompt_tokens": getattr(u, "prompt_tokens", 0),
            "completion_tokens": getattr(u, "completion_tokens", 0),
        }
        return resp.choices[0].message.content or ""
