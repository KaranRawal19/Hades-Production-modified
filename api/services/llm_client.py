"""
llm_client.py
Unified LLM client supporting both Groq and Ollama backends.

Provider selection (in priority order):
  1. Explicit `provider` argument passed to `call_llm()`
  2. GROQ_API_KEY present in env  →  groq
  3. Fallback                     →  ollama
"""

import time
import httpx
from api.core.config import settings


async def call_llm(
    prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 500,
    model: str | None = None,
    provider: str | None = None,
) -> tuple[str, int]:
    """
    Call the configured LLM and return (response_text, latency_ms).

    provider: "groq" | "ollama" | None (auto-detect)
    model:    override the default model for the selected provider
    """
    resolved_provider = provider or _resolve_provider()

    if resolved_provider == "groq":
        return await _call_groq(prompt, temperature, max_tokens, model)
    else:
        return await _call_ollama(prompt, temperature, max_tokens, model)


def _resolve_provider() -> str:
    """Pick groq if an API key is configured, otherwise fall back to ollama."""
    if settings.GROQ_API_KEY:
        return "groq"
    return "ollama"


async def _call_groq(
    prompt: str,
    temperature: float,
    max_tokens: int,
    model: str | None,
) -> tuple[str, int]:
    resolved_model = model or settings.GROQ_MODEL
    start = time.monotonic()
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": resolved_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        resp.raise_for_status()
        data = resp.json()
    latency_ms = int((time.monotonic() - start) * 1000)
    text = data["choices"][0]["message"]["content"].strip()
    return text, latency_ms


async def _call_ollama(
    prompt: str,
    temperature: float,
    max_tokens: int,
    model: str | None,
) -> tuple[str, int]:
    resolved_model = model or settings.OLLAMA_MODEL
    start = time.monotonic()
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            f"{settings.OLLAMA_HOST}/api/generate",
            json={
                "model": resolved_model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
        )
        resp.raise_for_status()
        data = resp.json()
    latency_ms = int((time.monotonic() - start) * 1000)
    return data.get("response", "").strip(), latency_ms
