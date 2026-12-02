import pytest
from fastapi.testclient import TestClient

from api.app import app
from providers import PROVIDERS, get_provider, litellm_model_name
from schema import Product, ProductCategory
from services.cache import check_cache, set_cache
from services.fetch_layer import fetch_products
from services.llm_config import LLMConfigError, resolve_llm_config
from services.request_context import budget_cap_var, serpapi_key_var
from tools.classify import classify_query_raw
from tools.scoring import extract_budget, filter_by_budget, score_products

client = TestClient(app)


def test_extract_budget():
    assert extract_budget("wireless headphones under $80") == 80.0
    assert extract_budget("laptop up to 1200") == 1200.0
    assert extract_budget("laptop under $1,200") == 1200.0
    assert extract_budget("macbook budget of $500") == 500.0
    assert extract_budget("headphones $200 or less") == 200.0
    assert extract_budget("a gift for 150 dollars") == 150.0
    assert extract_budget("under $1000, actually under $500") == 500.0
    assert extract_budget("just a plain query") is None


def test_classify_confident_and_unsure():
    assert classify_query_raw("wireless headphones").confidence >= 0.65
    assert classify_query_raw("something nice").confidence < 0.65


def test_classify_brand_names():
    result = classify_query_raw("i need apple macbook under $500")
    assert result.category == ProductCategory.Electronics
    assert result.confidence >= 0.65
    assert classify_query_raw("iphone 15").category == ProductCategory.Electronics
    assert classify_query_raw("nike shoes").category == ProductCategory.Fashion_Apparel
    assert classify_query_raw("air fryer").category == ProductCategory.Home_Kitchen
    assert classify_query_raw("hair dryer").category == ProductCategory.Beauty_Personal_Care
    # Multi-word phrases should outweigh a single brand word.
    assert classify_query_raw("dyson hair dryer").category == ProductCategory.Beauty_Personal_Care
    assert classify_query_raw("apple watch").category == ProductCategory.Electronics
    assert classify_query_raw("running shoes").category == ProductCategory.Sports_Outdoors


def test_classify_uses_word_boundaries():
    # "watch" inside "watching" must not push this into Fashion_Apparel.
    assert classify_query_raw("watching tv").category == ProductCategory.Electronics
    # "pan" inside "japanese" must not push this into Home_Kitchen.
    assert classify_query_raw("japanese recipes").confidence < 0.65


def test_budget_filter_never_returns_over_budget_products():
    def product(pid: str, price: float) -> Product:
        return Product(
            id=pid, title=f"MacBook {pid}", price=price, url="https://example.com",
            source="fallback", category=ProductCategory.Electronics,
        )

    expensive = [product("1", 999.0), product("2", 1200.0)]
    assert filter_by_budget(expensive, 500.0) == []

    mixed = expensive + [product("3", 450.0)]
    assert [p.id for p in filter_by_budget(mixed, 500.0)] == ["3"]


def test_macbook_under_500_returns_no_over_budget_products(monkeypatch):
    fake = [
        {"id": "m1", "title": "Apple MacBook Air M2", "price": 799.0, "url": "https://example.com/1", "source": "amazon.com"},
        {"id": "m2", "title": "Apple MacBook Pro 14", "price": 1299.0, "url": "https://example.com/2", "source": "bestbuy.com"},
    ]
    monkeypatch.setattr("tools.scoring.fetch_products", lambda category, query: fake)
    budget_cap_var.set(500.0)
    try:
        assert score_products(ProductCategory.Electronics, "apple macbook") == []

        fake.append({"id": "m3", "title": "Apple MacBook Air (refurbished)", "price": 450.0, "url": "https://example.com/3", "source": "amazon.com"})
        results = score_products(ProductCategory.Electronics, "apple macbook")
        assert [r.product.id for r in results] == ["m3"]
    finally:
        budget_cap_var.set(None)


def test_scoring_enforces_budget_from_request_context():
    serpapi_key_var.set(None)
    try:
        budget_cap_var.set(20.0)
        assert score_products(ProductCategory.Electronics, "macbook") == []

        budget_cap_var.set(500.0)
        assert score_products(ProductCategory.Electronics, "macbook")

        # A wrong model-supplied cap must not override the runtime-parsed budget.
        assert score_products(ProductCategory.Electronics, "macbook", budget_cap=20.0)
    finally:
        budget_cap_var.set(None)


def test_no_serpapi_key_uses_sample_data_and_does_not_cache():
    serpapi_key_var.set(None)
    results = fetch_products("electronics", "unit test query")
    assert results and all(r["source"] == "fallback" for r in results)
    assert check_cache("electronics:unit test query") is None


def test_cache_roundtrip():
    set_cache("k", [{"id": "1"}])
    assert check_cache("k") == [{"id": "1"}]


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_search_without_key_returns_missing_key_event():
    resp = client.post("/api/search/stream", json={"session_id": "t", "query": "headphones"})
    assert resp.status_code == 200
    assert '"code": "missing_key"' in resp.text


def test_validate_without_keys_returns_nulls():
    resp = client.post("/api/keys/validate")
    assert resp.json() == {"llm": None, "serpapi": None}


# ---- multi-provider config ------------------------------------------------

@pytest.mark.parametrize("provider_id", [pid for pid in PROVIDERS if pid != "custom"])
def test_model_name_prefixing_for_every_provider(provider_id):
    p = get_provider(provider_id)
    # No model chosen -> that provider's default, with its routing prefix.
    assert litellm_model_name(provider_id, "") == f"{p.prefix}{p.default_model}"
    # Any model the user picks (listed or typed in) is used as-is under the prefix.
    for model in (*p.models, "some-user-typed-model"):
        expected = model if model.startswith(p.prefix) else f"{p.prefix}{model}"
        assert litellm_model_name(provider_id, model) == expected


def test_user_chosen_model_reaches_llm_config():
    cfg = resolve_llm_config("openai", "gpt-4o", "k", None)
    assert cfg.model == "gpt-4o"
    assert cfg.litellm_model == "openai/gpt-4o"


def test_cannot_hop_to_another_litellm_backend():
    # A user can't use another backend's prefix to reach server-side credentials.
    assert litellm_model_name("openai", "bedrock/foo") == "openai/bedrock/foo"


def test_legacy_gemini_header_still_works():
    cfg = resolve_llm_config(None, None, None, None, legacy_gemini_key="AIza-test")
    assert cfg.provider == "gemini" and cfg.api_key == "AIza-test"


def test_missing_key_error():
    with pytest.raises(LLMConfigError) as e:
        resolve_llm_config("openai", None, "", None)
    assert e.value.code == "missing_key"


def test_unknown_provider_rejected():
    with pytest.raises(LLMConfigError):
        resolve_llm_config("nope", None, "k", None)


def test_custom_provider_needs_model_and_url():
    with pytest.raises(LLMConfigError):
        resolve_llm_config("custom", "m", "k", None)
    with pytest.raises(LLMConfigError):
        resolve_llm_config("custom", "", "k", "https://api.example.com/v1")


def test_custom_base_url_blocks_private_and_http():
    with pytest.raises(LLMConfigError):
        resolve_llm_config("custom", "m", "k", "https://127.0.0.1/v1")
    with pytest.raises(LLMConfigError):
        resolve_llm_config("custom", "m", "k", "http://example.com/v1")


def test_base_url_ignored_for_normal_providers():
    cfg = resolve_llm_config("openai", None, "k", "https://evil.example.com")
    assert cfg.base_url is None