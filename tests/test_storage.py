"""Unit tests for storage module."""

import json
import os
import re
import pytest

from app.storage import load_products, save_products, new_product_id


class TestLoadProducts:
    """Tests for load_products function."""

    def test_load_products_roundtrip(self, tmp_path, sample_products):
        """Save then load returns identical data."""
        filepath = tmp_path / "roundtrip.json"

        # Save
        save_products(sample_products, str(filepath))

        # Load
        loaded = load_products(str(filepath))

        assert loaded == sample_products
        assert len(loaded) == len(sample_products)

    def test_load_products_missing_file_returns_empty_list(self, tmp_path):
        """Missing file returns empty list (first-run friendly)."""
        filepath = tmp_path / "nonexistent.json"

        result = load_products(str(filepath))

        assert result == []
        assert isinstance(result, list)

    def test_load_products_malformed_json_raises_valueerror(self, tmp_path):
        """Malformed JSON raises ValueError with clear message."""
        filepath = tmp_path / "malformed.json"
        filepath.write_text("{not valid json")

        with pytest.raises(ValueError) as exc_info:
            load_products(str(filepath))

        assert "Malformed JSON" in str(exc_info.value)
        assert "malformed.json" in str(exc_info.value)

    def test_load_products_non_list_root_raises_valueerror(self, tmp_path):
        """Non-list JSON root raises ValueError."""
        filepath = tmp_path / "object_root.json"
        filepath.write_text('{"key": "value"}')

        with pytest.raises(ValueError) as exc_info:
            load_products(str(filepath))

        assert "expected list" in str(exc_info.value).lower()
        assert "dict" in str(exc_info.value)

    def test_load_products_string_root_raises_valueerror(self, tmp_path):
        """String JSON root raises ValueError."""
        filepath = tmp_path / "string_root.json"
        filepath.write_text('"just a string"')

        with pytest.raises(ValueError) as exc_info:
            load_products(str(filepath))

        assert "expected list" in str(exc_info.value).lower()


class TestSaveProducts:
    """Tests for save_products function."""

    def test_save_products_creates_file(self, tmp_path, sample_products):
        """Save creates the JSON file."""
        filepath = tmp_path / "new_file.json"

        save_products(sample_products, str(filepath))

        assert filepath.exists()
        with open(filepath) as f:
            data = json.load(f)
        assert data == sample_products

    def test_save_products_creates_parent_directory(self, tmp_path, sample_products):
        """Save creates parent directories if missing."""
        filepath = tmp_path / "nested" / "deep" / "products.json"

        save_products(sample_products, str(filepath))

        assert filepath.exists()

    def test_save_products_leaves_no_leftover_temp_files(self, tmp_path, sample_products):
        """Atomic write leaves no .tmp files on success."""
        filepath = tmp_path / "clean.json"

        save_products(sample_products, str(filepath))

        # Check for any temp files in directory
        files = list(tmp_path.iterdir())
        temp_files = [f for f in files if ".tmp" in f.name or f.name.startswith(".")]

        assert temp_files == [], f"Found leftover temp files: {temp_files}"
        assert len(files) == 1
        assert files[0].name == "clean.json"

    def test_save_products_overwrites_existing(self, tmp_path):
        """Save overwrites existing file content."""
        filepath = tmp_path / "overwrite.json"

        # Initial save
        save_products([{"id": "old"}], str(filepath))

        # Overwrite
        save_products([{"id": "new"}], str(filepath))

        loaded = load_products(str(filepath))
        assert len(loaded) == 1
        assert loaded[0]["id"] == "new"

    def test_save_products_writes_valid_json(self, tmp_path, sample_products):
        """Saved file contains valid, parseable JSON."""
        filepath = tmp_path / "valid.json"

        save_products(sample_products, str(filepath))

        # Read raw and parse
        content = filepath.read_text()
        parsed = json.loads(content)
        assert isinstance(parsed, list)
        assert len(parsed) == len(sample_products)


class TestNewProductId:
    """Tests for new_product_id function."""

    def test_new_product_id_format(self):
        """ID format is 'p-' followed by 8 hex characters."""
        product_id = new_product_id()

        assert product_id.startswith("p-")
        hex_part = product_id[2:]
        assert len(hex_part) == 8
        assert re.match(r"^[0-9a-f]{8}$", hex_part), f"Not valid hex: {hex_part}"

    def test_new_product_id_unique_across_100_draws(self):
        """100 generated IDs are all unique."""
        ids = [new_product_id() for _ in range(100)]

        unique_ids = set(ids)
        assert len(unique_ids) == 100, f"Found duplicates: {len(ids) - len(unique_ids)}"

    def test_new_product_id_returns_string(self):
        """Returns a string type."""
        product_id = new_product_id()

        assert isinstance(product_id, str)

    def test_new_product_id_consistent_length(self):
        """All generated IDs have consistent length."""
        ids = [new_product_id() for _ in range(50)]

        lengths = {len(pid) for pid in ids}
        assert lengths == {10}, f"Inconsistent lengths: {lengths}"  # "p-" + 8 chars = 10
