"""Storage module for Product Catalogue - atomic JSON persistence."""

import json
import os
import secrets
import tempfile
from pathlib import Path


DEFAULT_PATH = "data/products.json"


def load_products(path: str | None = None) -> list[dict]:
    """
    Load products from JSON file.

    Args:
        path: Path to JSON file. Defaults to data/products.json.

    Returns:
        List of product dicts. Empty list if file doesn't exist (first-run friendly).

    Raises:
        ValueError: If JSON is malformed or root is not a list.
    """
    if path is None:
        path = DEFAULT_PATH

    filepath = Path(path)

    if not filepath.exists():
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Malformed JSON in {path}: {e}") from e

    if not isinstance(data, list):
        raise ValueError(
            f"Invalid JSON structure in {path}: expected list at root, got {type(data).__name__}"
        )

    return data


def save_products(products: list[dict], path: str | None = None) -> None:
    """
    Save products to JSON file atomically.

    Uses write-to-temp-then-replace strategy to prevent corruption on crash.

    Args:
        products: List of product dicts to save.
        path: Path to JSON file. Defaults to data/products.json.
    """
    if path is None:
        path = DEFAULT_PATH

    filepath = Path(path)

    # Ensure parent directory exists
    filepath.parent.mkdir(parents=True, exist_ok=True)

    # Write to temp file in same directory (required for atomic os.replace)
    fd, temp_path = tempfile.mkstemp(
        dir=filepath.parent,
        prefix=".tmp_",
        suffix=".json"
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())  # Force write to disk before replace

        # Atomic replace - POSIX and Windows safe
        os.replace(temp_path, filepath)

    except Exception:
        # Clean up temp file on any failure
        try:
            os.unlink(temp_path)
        except OSError:
            pass
        raise


def new_product_id() -> str:
    """
    Generate a new unique product ID.

    Returns:
        ID string in format "p-xxxxxxxx" (8 random hex chars).
    """
    return f"p-{secrets.token_hex(4)}"
