import re
import statistics

from agents import function_tool

from schema import Product, ProductCategory, ScoredProduct
from services.fetch_layer import fetch_products
from services.request_context import budget_cap_var

TRUSTED_RETAILERS = {
    "amazon.com", "walmart", "walmart.com", "best buy", "bestbuy.com",
    "samsung", "samsung.com", "target", "target.com", "costco",
    "b&h photo video", "newegg", "newegg.com",
}

_BUDGET_RE = re.compile(
    r"(?:under|below|less than|cheaper than|max(?:imum)?|up to|within|at most|budget(?:\s+of|\s+is)?)\s*\$?\s*([\d,]+(?:\.\d+)?)"
    r"|\$\s*([\d,]+(?:\.\d+)?)\s*(?:or less|max(?:imum)?|budget)"
    r"|([\d,]+(?:\.\d+)?)\s*(?:dollars?|usd|bucks)\s*(?:or less|max(?:imum)?|budget)?",
    re.IGNORECASE,
)


def _amount(raw: str) -> float:
    return float(raw.replace(",", ""))


def extract_budget(query: str) -> float | None:
    """Detect an explicit max price the user mentioned, e.g. 'under $100',
    'under $1,200', 'budget of 500', '$200 or less' or '150 dollars'.

    When a request mentions more than one amount (e.g. the original query plus a
    correction such as "actually under $500"), the last mention wins.
    """
    matches = list(_BUDGET_RE.finditer(query))
    if not matches:
        return None
    raw = next(group for group in matches[-1].groups() if group is not None)
    return _amount(raw)


def is_trusted(source: str) -> bool:
    return source.strip().lower() in TRUSTED_RETAILERS


def filter_by_budget(products: list[Product], budget: float | None) -> list[Product]:
    """Keep only products that respect the stated budget.

    When no product fits, the result is empty — never silently fall back to
    over-budget products just to show something.
    """
    if not products:
        return []

    if budget is None:
        median_price = statistics.median([p.price for p in products])
        outlier_floor = median_price * 0.6
        return [p for p in products if p.price >= outlier_floor]

    valid = [p for p in products if budget * 0.1 <= p.price <= budget]
    if not valid:
        valid = [p for p in products if p.price <= budget]
    return valid


def score_products(
    category: ProductCategory, query: str, budget_cap: float | None = None
) -> list[ScoredProduct]:
    """Pure scoring core. See `normalize_and_score_products` for the tool contract."""
    raw = fetch_products(category.value, query)
    products = [
        Product(
            id=p["id"], title=p["title"], price=p["price"],
            url=p["url"], source=p.get("source", "fallback"),
            category=category,
            image_url=p.get("image_url"),
            rating=p.get("rating"),
            reviews_count=p.get("reviews_count"),
            delivery=p.get("delivery"),
            old_price=p.get("old_price"),
        )
        for p in raw
    ]

    budget = budget_cap_var.get()
    if budget is None:
        budget = budget_cap
    if budget is None:
        budget = extract_budget(query)

    valid_products = filter_by_budget(products, budget)
    if not valid_products:
        return []

    query_words = set(query.lower().split())
    median_price = statistics.median([p.price for p in products])
    valid_prices = [p.price for p in valid_products]
    min_price = min(valid_prices)
    max_price = max(valid_prices)
    price_range = max_price - min_price if max_price > min_price else 1.0

    scored = []
    for p in valid_products:
        title_words = set(p.title.lower().split())
        matches = query_words & title_words
        relevance = len(matches) / max(len(query_words), 1)

        price_score = 1.0 - (p.price - min_price) / price_range
        median_closeness = 1 - abs(p.price - median_price) / max_price
        trust_bonus = 0.15 if is_trusted(p.source) else 0.0

        if budget is not None:
            total = 0.6 * relevance + 0.25 * price_score + trust_bonus
        else:
            total = 0.65 * relevance + 0.1 * price_score + 0.1 * median_closeness + trust_bonus

        scored.append(ScoredProduct(
            product=p,
            relevance_score=round(relevance, 3),
            price_score=round(price_score, 3),
            total_score=round(min(total, 1.0), 3),
        ))

    scored.sort(key=lambda s: s.total_score, reverse=True)
    return scored


@function_tool
def normalize_and_score_products(
    category: ProductCategory, query: str, budget_cap: float | None = None
) -> list[ScoredProduct]:
    """Score and filter products for a given category and query.

    Re-fetches the same products `search_products` just found (this hits the fetch-layer
    cache, so it's free) instead of taking them as an argument. Product data must never be
    round-tripped through the model as a tool argument — asked to retype a whole product list
    to hand it to this tool, the model reliably keeps required fields like title/price/url but
    silently drops or nulls optional ones (image_url in particular) since nothing here reads
    them for scoring, so it doesn't preserve them faithfully. Re-deriving the list in Python
    guarantees every field, including images, survives intact.

    budget_cap: an explicit max price parsed from the user's request (e.g. 500.0 for
    "under $500"). The runtime also sets this in a request-scoped context variable, and
    that value takes precedence, so omitting or mis-parsing it here cannot lose the
    constraint. If neither is available, the tool falls back to parsing a budget
    phrase out of `query`.
    """
    return score_products(category, query, budget_cap)
