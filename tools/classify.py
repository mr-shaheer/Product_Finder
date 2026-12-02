import re

from agents import function_tool

from schema import ClassifiedQuery, ProductCategory

# Common product types and brand names. Used for a fast, deterministic first pass;
# the orchestrator LLM handles low-confidence queries as a fallback.
KEYWORDS: dict[ProductCategory, list[str]] = {
    ProductCategory.Electronics: [
        "phone", "laptop", "headphone", "earbud", "charger", "cable", "tablet",
        "camera", "speaker", "tv", "monitor", "computer", "desktop", "keyboard",
        "mouse", "printer", "router", "smartwatch", "console", "drone", "projector",
        "macbook", "mac book", "imac", "mac mini", "mac studio", "mac pro",
        "iphone", "ipad", "ipod", "airpods", "apple watch",
        "thinkpad", "chromebook", "surface", "galaxy", "pixel", "playstation",
        "xbox", "nintendo", "switch", "kindle", "airtag",
        "apple", "samsung", "dell", "hp", "lenovo", "asus", "acer", "sony",
        "microsoft", "google", "lg", "beats", "bose", "logitech", "nvidia",
    ],
    ProductCategory.Fashion_Apparel: [
        "shirt", "jeans", "dress", "shoes", "jacket", "hat", "socks", "belt",
        "watch", "sneaker", "hoodie", "sweater", "coat", "pants", "shorts",
        "skirt", "boots", "sandals", "scarf", "bag", "backpack", "purse",
        "nike", "adidas", "puma", "reebok", "levi", "zara", "uniqlo",
    ],
    ProductCategory.Home_Kitchen: [
        "pan", "pot", "cup", "plate", "knife", "blender", "toaster", "furniture",
        "lamp", "decor", "mug", "kettle", "microwave", "oven", "fridge",
        "refrigerator", "vacuum", "mattress", "pillow", "chair", "table", "desk",
        "sofa", "couch", "cookware", "air fryer", "coffee maker", "dishwasher",
        "dyson", "ikea", "kitchenaid",
    ],
    ProductCategory.Beauty_Personal_Care: [
        "serum", "moisturizer", "shampoo", "soap", "cream", "lipstick", "perfume",
        "toothbrush", "makeup", "mascara", "lotion", "cleanser", "sunscreen",
        "conditioner", "deodorant", "razor", "skincare", "hair dryer", "straightener",
    ],
    ProductCategory.Sports_Outdoors: [
        "yoga", "gym", "hiking", "bike", "bicycle", "tent", "water bottle",
        "racket", "ball", "dumbbell", "treadmill", "camping", "fishing",
        "running shoes", "helmet", "kayak", "golf", "fitness",
    ],
}


def _matches_keyword(query_lower: str, keyword: str) -> bool:
    pattern = r"\b" + re.escape(keyword.lower()) + r"(?:es|s)?\b"
    return re.search(pattern, query_lower) is not None


def classify_query_raw(query: str) -> ClassifiedQuery:
    query_lower = query.lower()

    best_category = ProductCategory.Electronics
    best_score = 0
    for category, words in KEYWORDS.items():
        score = sum(
            1 + w.count(" ") for w in words if _matches_keyword(query_lower, w)
        )
        if score > best_score:
            best_score = score
            best_category = category

    return ClassifiedQuery(
        category=best_category,
        original_query=query,
        confidence=min(0.5 + best_score * 0.15, 0.98),
        reasoning=f"Query contains {best_score} keyword(s) matching {best_category.value.replace('_', ' ')}.",
    )


classify_query = function_tool(classify_query_raw)