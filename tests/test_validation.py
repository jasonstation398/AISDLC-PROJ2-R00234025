"""Tests for product validation module."""

import pytest
from app.validation import validate_product


# =============================================================================
# Required fields
# =============================================================================

def test_validate_when_all_fields_valid_then_returns_empty_errors():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []


def test_validate_when_name_missing_then_returns_error():
    # Arrange
    product = {"category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "name is required" in errors


def test_validate_when_category_missing_then_returns_error():
    # Arrange
    product = {"name": "Widget", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "category is required" in errors


def test_validate_when_price_missing_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "price is required" in errors


def test_validate_when_quantity_missing_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": 9.99}
    # Act
    errors = validate_product(product)
    # Assert
    assert "quantity is required" in errors


# =============================================================================
# Type coercion
# =============================================================================

def test_validate_when_price_is_string_then_coerces_to_float():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": "9.99", "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []
    assert product["price"] == 9.99
    assert isinstance(product["price"], float)


def test_validate_when_quantity_is_string_then_coerces_to_int():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": 9.99, "quantity": "5"}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []
    assert product["quantity"] == 5
    assert isinstance(product["quantity"], int)


def test_validate_when_price_not_coercible_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": "abc", "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "price must be a valid number" in errors


def test_validate_when_quantity_not_coercible_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": 9.99, "quantity": "abc"}
    # Act
    errors = validate_product(product)
    # Assert
    assert "quantity must be a valid integer" in errors


# =============================================================================
# Boundary values — zero and negative
# =============================================================================

def test_validate_when_price_zero_then_valid():
    # Arrange
    product = {"name": "Free Sample", "category": "promo", "price": 0, "quantity": 1}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []


def test_validate_when_price_negative_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": -5.00, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "price must be >= 0" in errors


def test_validate_when_quantity_zero_then_valid():
    # Arrange
    product = {"name": "Out of Stock", "category": "tools", "price": 9.99, "quantity": 0}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []


def test_validate_when_quantity_negative_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": 9.99, "quantity": -1}
    # Act
    errors = validate_product(product)
    # Assert
    assert "quantity must be >= 0" in errors


# =============================================================================
# Boundary values — empty string and None
# =============================================================================

def test_validate_when_name_empty_string_then_returns_error():
    # Arrange
    product = {"name": "", "category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "name cannot be empty" in errors


def test_validate_when_name_none_then_returns_error():
    # Arrange
    product = {"name": None, "category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "name is required" in errors


def test_validate_when_category_empty_string_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "category cannot be empty" in errors


def test_validate_when_price_none_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "tools", "price": None, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "price is required" in errors


# =============================================================================
# Boundary values — max length
# =============================================================================

def test_validate_when_name_exceeds_max_length_then_returns_error():
    # Arrange
    product = {"name": "A" * 201, "category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "name must be <= 200 characters" in errors


def test_validate_when_name_at_max_length_then_valid():
    # Arrange
    product = {"name": "A" * 200, "category": "tools", "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert errors == []


def test_validate_when_category_exceeds_max_length_then_returns_error():
    # Arrange
    product = {"name": "Widget", "category": "C" * 101, "price": 9.99, "quantity": 10}
    # Act
    errors = validate_product(product)
    # Assert
    assert "category must be <= 100 characters" in errors


# =============================================================================
# Multi-error collection
# =============================================================================

def test_validate_when_multiple_fields_invalid_then_returns_all_errors():
    # Arrange
    product = {"name": "", "category": None, "price": -5, "quantity": "abc"}
    # Act
    errors = validate_product(product)
    # Assert
    assert len(errors) >= 4
    assert "name cannot be empty" in errors
    assert "category is required" in errors
    assert "price must be >= 0" in errors
    assert "quantity must be a valid integer" in errors


def test_validate_when_all_fields_missing_then_returns_all_required_errors():
    # Arrange
    product = {}
    # Act
    errors = validate_product(product)
    # Assert
    assert "name is required" in errors
    assert "category is required" in errors
    assert "price is required" in errors
    assert "quantity is required" in errors
    assert len(errors) == 4
