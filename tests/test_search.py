"""Unit tests for search module."""

import pytest
from app.search import (
    score_product,
    search_products,
    filter_by_category,
    sort_products,
    unique_categories,
)


class TestScoreProduct:
    """Tests for score_product function."""

    def test_score_product_returns_zero_for_empty_query(self, sample_products):
        """Empty query returns score of 0."""
        product = sample_products[0]

        assert score_product("", product) == 0.0
        assert score_product("   ", product) == 0.0

    def test_exact_name_match_outranks_description_only_match(self):
        """Product with name match scores higher than description-only match."""
        # Arrange
        name_match = {
            "id": "p-1",
            "name": "Wireless Mouse",
            "category": "Electronics",
            "description": "A pointing device"
        }
        desc_match = {
            "id": "p-2",
            "name": "USB Receiver",
            "category": "Electronics",
            "description": "For wireless mouse connectivity"
        }

        # Act
        score_name = score_product("mouse", name_match)
        score_desc = score_product("mouse", desc_match)

        # Assert
        assert score_name > score_desc, (
            f"Name match ({score_name}) should outrank description match ({score_desc})"
        )

    def test_typo_in_query_still_surfaces_intended_product(self, sample_products):
        """Typo 'keybord' still matches 'Mechanical Keyboard'."""
        keyboard = next(p for p in sample_products if "Keyboard" in p["name"])

        score = score_product("keybord", keyboard)

        assert score > 100, f"Typo should still score well, got {score}"

    def test_word_order_swap_still_works(self, sample_products):
        """'keyboard mechanical' still matches 'Mechanical Keyboard'."""
        keyboard = next(p for p in sample_products if "Keyboard" in p["name"])

        score = score_product("keyboard mechanical", keyboard)

        assert score > 200, f"Word-order swap should score well, got {score}"


class TestSearchProducts:
    """Tests for search_products function."""

    def test_empty_query_returns_empty_list(self, sample_products):
        """Empty query returns empty list (no results without search term)."""
        result = search_products(sample_products, "")

        assert result == []

    def test_non_matching_query_returns_empty_list(self, sample_products):
        """Query with no character overlap returns empty list."""
        # Use high min_score to filter out fuzzy false positives
        result = search_products(sample_products, "zzz999", min_score=200)

        assert result == []
        assert isinstance(result, list)

    def test_matching_query_returns_results_sorted_by_score(self, sample_products):
        """Matching query returns products sorted by relevance."""
        result = search_products(sample_products, "mouse", min_score=50)

        assert len(result) >= 1
        assert result[0]["name"] == "Wireless Mouse"

    def test_typo_query_finds_correct_product(self, sample_products):
        """'keybord' typo finds 'Mechanical Keyboard'."""
        result = search_products(sample_products, "keybord", min_score=50)

        assert len(result) >= 1
        assert result[0]["name"] == "Mechanical Keyboard"


class TestFilterByCategory:
    """Tests for filter_by_category function."""

    def test_filter_by_category_is_case_insensitive(self, sample_products):
        """Category filter works regardless of case."""
        result_lower = filter_by_category(sample_products, "electronics")
        result_upper = filter_by_category(sample_products, "ELECTRONICS")
        result_mixed = filter_by_category(sample_products, "ElEcTrOnIcS")

        assert len(result_lower) == 2
        assert len(result_upper) == 2
        assert len(result_mixed) == 2
        assert all(p["category"] == "Electronics" for p in result_lower)

    def test_filter_by_category_with_empty_string_returns_all(self, sample_products):
        """Empty category string returns all products."""
        result = filter_by_category(sample_products, "")

        assert len(result) == len(sample_products)

    def test_filter_by_category_with_none_returns_all(self, sample_products):
        """None category returns all products."""
        result = filter_by_category(sample_products, None)

        assert len(result) == len(sample_products)

    def test_filter_by_category_returns_only_matching(self, sample_products):
        """Filter returns only products in specified category."""
        result = filter_by_category(sample_products, "Kitchen")

        assert len(result) == 2
        assert all(p["category"] == "Kitchen" for p in result)
        names = {p["name"] for p in result}
        assert "Blender Pro" in names
        assert "Kitchen Scale" in names


class TestSortProducts:
    """Tests for sort_products function."""

    def test_sort_by_price_ascending(self, sample_products):
        """Sort by price ascending orders lowest first."""
        result = sort_products(sample_products, "price", descending=False)

        prices = [p["price"] for p in result]
        assert prices == sorted(prices), "Prices should be in ascending order"
        assert result[0]["price"] == 19.99  # Kitchen Scale
        assert result[-1]["price"] == 89.99  # Mechanical Keyboard

    def test_sort_by_price_descending(self, sample_products):
        """Sort by price descending orders highest first."""
        result = sort_products(sample_products, "price", descending=True)

        prices = [p["price"] for p in result]
        assert prices == sorted(prices, reverse=True), "Prices should be in descending order"
        assert result[0]["price"] == 89.99  # Mechanical Keyboard
        assert result[-1]["price"] == 19.99  # Kitchen Scale

    def test_sort_by_name_ascending(self, sample_products):
        """Sort by name ascending orders alphabetically."""
        result = sort_products(sample_products, "name", descending=False)

        names = [p["name"] for p in result]
        assert names[0] == "Blender Pro"
        assert names == sorted(names, key=str.lower)

    def test_sort_by_quantity(self, sample_products):
        """Sort by quantity works correctly."""
        result = sort_products(sample_products, "quantity", descending=True)

        quantities = [p["quantity"] for p in result]
        assert quantities == sorted(quantities, reverse=True)

    def test_sort_rejects_unknown_field_gracefully(self, sample_products):
        """Unknown sort field raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            sort_products(sample_products, "unknown_field")

        assert "unknown_field" in str(exc_info.value)
        assert "Allowed" in str(exc_info.value)

    def test_sort_returns_new_list(self, sample_products):
        """Sort returns a new list, not mutating original."""
        original_order = [p["id"] for p in sample_products]

        result = sort_products(sample_products, "price")

        current_order = [p["id"] for p in sample_products]
        assert current_order == original_order, "Original list should not be mutated"
        assert result is not sample_products


class TestUniqueCategories:
    """Tests for unique_categories function."""

    def test_unique_categories_returns_sorted_deduped(self, sample_products):
        """Returns sorted, deduplicated category list."""
        result = unique_categories(sample_products)

        assert result == ["Electronics", "Fitness", "Kitchen"]
        assert result == sorted(result)
        assert len(result) == len(set(result))

    def test_unique_categories_empty_list(self):
        """Empty product list returns empty categories."""
        result = unique_categories([])

        assert result == []

    def test_unique_categories_handles_none_category(self):
        """Products with None category are excluded."""
        products = [
            {"id": "p-1", "name": "Test", "category": "A"},
            {"id": "p-2", "name": "Test2", "category": None},
            {"id": "p-3", "name": "Test3", "category": "B"},
        ]

        result = unique_categories(products)

        assert result == ["A", "B"]
        assert None not in result
