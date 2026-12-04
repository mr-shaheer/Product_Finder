from __future__ import annotations

from dataclasses import dataclass

from providers import DEFAULT_PROVIDER, PROVIDERS, get_provider, litellm_model_name


class LLMConfigError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    model: str
    api_key: str
    base_url: str | None = None

    @property
    def provider_label(self) -> str:
        return get_provider(self.provider).label

    @property
    def litellm_model(self) -> str:
        return litellm_model_name(self.provider, self.model)


def resolve_llm_config(
    provider: str | None,
    model: str | None,
    api_key: str | None,
    base_url: str | None,
    legacy_gemini_key: str | None = None,
) -> LLMConfig:
    """Resolve request auth into a provider config.

    Model/base URL are intentionally ignored for fixed providers: the backend
    selects the model. Legacy args are kept for backward-compatible callers.
    """
    key = (api_key or "").strip()
    provider_id = (provider or "").strip().lower()

    if not key and (legacy_gemini_key or "").strip():
        key = legacy_gemini_key.strip()  # type: ignore[union-attr]
        provider_id = provider_id or "gemini"

    provider_id = provider_id or DEFAULT_PROVIDER

    if not key:
        raise LLMConfigError("missing_key", "Add your API key (key icon, top right) to start searching.")
    if provider_id not in PROVIDERS:
        raise LLMConfigError("invalid_config", f"Unknown provider '{provider_id}'.")

    _ = model, base_url
    fixed_model = get_provider(provider_id).model
    return LLMConfig(provider=provider_id, model=fixed_model, api_key=key, base_url=None)