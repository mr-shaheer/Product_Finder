from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    prefix: str
    model: str 


PROVIDERS: dict[str, Provider] = {
    p.id: p
    for p in [
        Provider("gemini", "Google Gemini", "gemini/", "gemini-3.5-flash-lite"),
        Provider("openai", "OpenAI", "openai/", "gpt-5.2-mini"),
        Provider("anthropic", "Anthropic", "anthropic/", "claude-4.5-haiku"),
        Provider("groq", "Groq", "groq/", "qwen-3.8-27b"),
        Provider("openrouter", "OpenRouter", "openrouter/", "nvidia/nemotron-3-ultra-550b:free"),
        Provider("deepseek", "DeepSeek", "deepseek/", "deepseek-v4.1-flash"),
        Provider("mistral", "Mistral", "mistral/", "mistral-large-4"),
        Provider("together", "Together AI", "together_ai/", "meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8"),
    ]
}

DEFAULT_PROVIDER = "gemini"


def get_provider(provider_id: str) -> Provider:
    return PROVIDERS[provider_id]


def litellm_model_name(provider_id: str, _model: str = "") -> str:
    """Return the fixed LiteLLM-routed model for a provider.

    User-supplied model values are intentionally ignored: the backend chooses
    the model for each provider.
    """
    p = get_provider(provider_id)
    model = p.model
    if model.startswith(p.prefix):
        return model
    return f"{p.prefix}{model}"