import os

from openai import OpenAI

# Works with an OpenAI key (sk-...) or an OpenRouter key (sk-or-...).
# The client is created on first use, so the app starts even without a key.
_client = None


def _settings():
    key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
    model = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()
    if key.startswith("sk-or-") or (base_url and "openrouter.ai" in base_url):
        base_url = base_url or "https://openrouter.ai/api/v1"
        if "/" not in model:
            model = f"openai/{model}"
    return key, base_url, model


def llm_available() -> bool:
    return bool(_settings()[0])


def call_gpt4(prompt: str) -> str:
    global _client
    key, base_url, model = _settings()
    if not key:
        raise RuntimeError("No OPENAI_API_KEY configured")
    if _client is None:
        _client = OpenAI(api_key=key, base_url=base_url, timeout=60, max_retries=1)
    response = _client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a senior data science consultant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content
