"""Integration tests for Product Catalogue end-to-end flows."""

import pytest
from app.storage import load_products


class TestCreateProduct:
    """Tests for product creation flow."""

    def test_create_save_reload_persists_to_json(self, client, temp_data_file):
        """Create → save → reload: product persists in JSON file."""
        # Arrange: verify empty state
        assert load_products(temp_data_file) == []

        # Act: create product via POST
        response = client.post("/products/new", data={
            "name": "Test Widget",
            "category": "Testing",
            "price": "19.99",
            "quantity": "10",
            "description": "A test product",
        }, follow_redirects=True)

        # Assert: HTTP success
        assert response.status_code == 200
        assert b"created successfully" in response.data

        # Assert: persisted to JSON
        products = load_products(temp_data_file)
        assert len(products) == 1
        assert products[0]["name"] == "Test Widget"
        assert products[0]["category"] == "Testing"
        assert products[0]["price"] == 19.99
        assert products[0]["quantity"] == 10
        assert products[0]["description"] == "A test product"
        assert products[0]["id"].startswith("p-")

    def test_invalid_create_returns_errors_and_does_not_mutate_json(
        self, client, temp_data_file
    ):
        """Invalid create returns errors and does not write to JSON."""
        # Arrange: verify empty state
        assert load_products(temp_data_file) == []

        # Act: submit invalid data (missing name, negative price)
        response = client.post("/products/new", data={
            "name": "",
            "category": "Testing",
            "price": "-5.00",
            "quantity": "10",
            "description": "",
        })

        # Assert: HTTP 400 with error messages
        assert response.status_code == 400
        assert b"name" in response.data.lower()

        # Assert: JSON file unchanged (still empty)
        products = load_products(temp_data_file)
        assert products == []


class TestEditProduct:
    """Tests for product edit flow."""

    def test_edit_persists_changes_to_json(self, seeded_client, seeded_data_file):
        """Edit persists updated fields to JSON file."""
        # Arrange: verify original data
        products = load_products(seeded_data_file)
        original = next(p for p in products if p["id"] == "p-001")
        assert original["name"] == "Wireless Mouse"
        assert original["price"] == 29.99

        # Act: edit product
        response = seeded_client.post("/products/p-001/edit", data={
            "name": "Updated Mouse",
            "category": "Electronics",
            "price": "39.99",
            "quantity": "100",
            "description": "Updated description",
        }, follow_redirects=True)

        # Assert: HTTP success
        assert response.status_code == 200
        assert b"updated successfully" in response.data

        # Assert: changes persisted to JSON
        products = load_products(seeded_data_file)
        updated = next(p for p in products if p["id"] == "p-001")
        assert updated["name"] == "Updated Mouse"
        assert updated["price"] == 39.99
        assert updated["quantity"] == 100
        assert updated["description"] == "Updated description"

    def test_edit_nonexistent_returns_404(self, seeded_client):
        """Edit non-existent product returns 404."""
        response = seeded_client.get("/products/p-nonexistent/edit")
        assert response.status_code == 404


class TestDeleteProduct:
    """Tests for product deletion flow."""

    def test_delete_removes_from_json(self, seeded_client, seeded_data_file):
        """Delete removes product from JSON file."""
        # Arrange: verify product exists
        products = load_products(seeded_data_file)
        assert any(p["id"] == "p-001" for p in products)
        original_count = len(products)

        # Act: delete product
        response = seeded_client.post(
            "/products/p-001/delete",
            follow_redirects=True
        )

        # Assert: HTTP success
        assert response.status_code == 200
        assert b"deleted" in response.data

        # Assert: removed from JSON
        products = load_products(seeded_data_file)
        assert len(products) == original_count - 1
        assert not any(p["id"] == "p-001" for p in products)

    def test_delete_nonexistent_returns_404(self, seeded_client):
        """Delete non-existent product returns 404."""
        response = seeded_client.post("/products/p-nonexistent/delete")
        assert response.status_code == 404


class TestSearchFilterSort:
    """Tests for search, filter, and sort composition."""

    def test_composed_query_returns_200(self, seeded_client):
        """Composed search + filter + sort returns 200."""
        response = seeded_client.get(
            "/?q=mouse&category=Electronics&sort=price&dir=asc"
        )
        assert response.status_code == 200
        assert b"Wireless Mouse" in response.data

    def test_search_only(self, seeded_client):
        """Search-only query returns matching results."""
        response = seeded_client.get("/?q=yoga")
        assert response.status_code == 200
        assert b"Yoga Mat" in response.data

    def test_filter_only(self, seeded_client):
        """Category filter returns only matching products."""
        response = seeded_client.get("/?category=Electronics")
        assert response.status_code == 200
        assert b"Wireless Mouse" in response.data
        assert b"Mechanical Keyboard" in response.data
        assert b"Yoga Mat" not in response.data

    def test_sort_price_ascending(self, seeded_client):
        """Sort by price ascending orders correctly."""
        response = seeded_client.get("/?sort=price&dir=asc")
        assert response.status_code == 200
        # Yoga Mat ($24.99) should appear before Mechanical Keyboard ($89.99)
        data = response.data.decode()
        yoga_pos = data.find("Yoga Mat")
        keyboard_pos = data.find("Mechanical Keyboard")
        assert yoga_pos < keyboard_pos


class TestEmptyState:
    """Tests for empty catalogue handling."""

    def test_empty_catalogue_renders_empty_state(self, client):
        """Empty catalogue shows empty state message."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"No products found" in response.data
        assert b"Add your first product" in response.data
