"""Search module for Product Catalogue - weighted multi-field fuzzy search."""

import re
from rapidfuzz import fuzz


ALLOWED_SORT_FIELDS = {"name", "price", "quantity", "category"}
EXACT_TOKEN_BONUS = 100  # Bonus for whole-word matches in name/category


def _best_match(query: str, text: str) -> float:
    """Return best fuzzy score between partial_ratio and token_set_ratio."""
    if not text:
        return 0.0
    query_lower = query.lower()
    text_lower = text.lower()
    return max(
        fuzz.partial_ratio(query_lower, text_lower),
        fuzz.token_set_ratio(query_lower, text_lower)
    )


def _best_match_strict(query: str, text: str) -> float:
    """Return best fuzzy score using stricter ratio + token_set_ratio (for name field)."""
    if not text:
        return 0.0
    query_lower = query.lower()
    text_lower = text.lower()
    return max(
        fuzz.ratio(query_lower, text_lower),
        fuzz.token_set_ratio(query_lower, text_lower)
    )


def _exact_token_bonus(query: str, text: str) -> float:
    """
    Return bonus points if query appears as a whole word in text.

    Case-insensitive. Returns EXACT_TOKEN_BONUS if found, 0 otherwise.
    """
    if not query or not text:
        return 0.0
    # Match query as whole word (word boundaries)
    pattern = r'\b' + re.escape(query.lower()) + r'\b'
    if re.search(pattern, text.lower()):
        return EXACT_TOKEN_BONUS
    return 0.0


def score_product(query: str, product: dict) -> float:
    """
    Calculate weighted relevance score for a product.

    Formula: 3 * best(query, name) + 2 * best(query, category) + 1 * best(query, description)
             + exact_token_bonus (if query is whole word in name or category)
    Max possible score: 700 (600 base + 100 bonus)

    Args:
        query: Search query string.
        product: Product dict with name, category, description fields.

    Returns:
        Relevance score as float.
    """
    if not query or not query.strip():
        return 0.0

    query = query.strip()

    name = product.get("name") or ""
    category = product.get("category") or ""
    description = product.get("description") or ""

    # Base weighted score
    score = (
        3 * _best_match_strict(query, name)  # strict for name (avoid partial false positives)
        + 2 * _best_match(query, category)
        + 1 * _best_match(query, description)
    )

    # Exact-token bonus: boost if query appears as whole word in name or category
    score += _exact_token_bonus(query, name)
    score += _exact_token_bonus(query, category)

    return score


def search_products(
    products: list[dict],
    query: str,
    min_score: float = 250
) -> list[dict]:
    """
    Search products by fuzzy query, return matches above min_score.

    Args:
        products: List of product dicts.
        query: Search query string.
        min_score: Minimum score threshold (default 250, tuned to filter noise).

    Returns:
        List of matching products sorted by score descending.
    """
    if not query or not query.strip():
        return []

    scored = []
    for product in products:
        score = score_product(query, product)
        if score >= min_score:
            scored.append((score, product))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [product for _, product in scored]


def filter_by_category(products: list[dict], category: str) -> list[dict]:
    """
    Filter products by exact category match (case-insensitive).

    Args:
        products: List of product dicts.
        category: Category to filter by.

    Returns:
        List of products in the specified category.
    """
    if not category:
        return list(products)

    category_lower = category.lower()
    return [
        p for p in products
        if (p.get("category") or "").lower() == category_lower
    ]


def sort_products(
    products: list[dict],
    sort_by: str,
    descending: bool = False
) -> list[dict]:
    """
    Sort products by a field.

    Args:
        products: List of product dicts.
        sort_by: Field to sort by. Must be one of: name, price, quantity, category.
        descending: Sort in descending order if True.

    Returns:
        New sorted list of products.

    Raises:
        ValueError: If sort_by is not an allowed field.
    """
    if sort_by not in ALLOWED_SORT_FIELDS:
        raise ValueError(
            f"Invalid sort field '{sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
        )

    def sort_key(product: dict):
        value = product.get(sort_by)
        # Handle None values - sort them last
        if value is None:
            return (1, "")
        # Strings sort case-insensitively
        if isinstance(value, str):
            return (0, value.lower())
        return (0, value)

    return sorted(products, key=sort_key, reverse=descending)


def unique_categories(products: list[dict]) -> list[str]:
    """
    Get unique category names from products.

    Args:
        products: List of product dicts.

    Returns:
        Sorted list of unique category strings.
    """
    categories = set()
    for product in products:
        category = product.get("category")
        if category:
            categories.add(category)
    return sorted(categories)
