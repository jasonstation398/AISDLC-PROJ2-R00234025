"""Shared test fixtures for integration tests."""

import json
import tempfile
import os
import pytest

from app import create_app


@pytest.fixture
def temp_data_file():
    """Create a temporary JSON file for testing."""
    fd, path = tempfile.mkstemp(suffix=".json")
    # Initialize with empty list
    with os.fdopen(fd, "w") as f:
        json.dump([], f)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture
def seeded_data_file():
    """Create a temporary JSON file with seed data."""
    fd, path = tempfile.mkstemp(suffix=".json")
    seed_data = [
        {
            "id": "p-001",
            "name": "Wireless Mouse",
            "category": "Electronics",
            "price": 29.99,
            "quantity": 50,
            "description": "Ergonomic optical mouse"
        },
        {
            "id": "p-002",
            "name": "Mechanical Keyboard",
            "category": "Electronics",
            "price": 89.99,
            "quantity": 30,
            "description": "RGB backlit switches"
        },
        {
            "id": "p-003",
            "name": "Yoga Mat",
            "category": "Fitness",
            "price": 24.99,
            "quantity": 60,
            "description": "Non-slip exercise mat"
        },
    ]
    with os.fdopen(fd, "w") as f:
        json.dump(seed_data, f)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture
def app(temp_data_file):
    """Create Flask app with empty temp data file."""
    return create_app(data_file=temp_data_file)


@pytest.fixture
def seeded_app(seeded_data_file):
    """Create Flask app with seeded temp data file."""
    return create_app(data_file=seeded_data_file)


@pytest.fixture
def client(app):
    """Flask test client with empty data."""
    return app.test_client()


@pytest.fixture
def seeded_client(seeded_app):
    """Flask test client with seeded data."""
    return seeded_app.test_client()


@pytest.fixture
def sample_products():
    """Sample product list for unit tests."""
    return [
        {
            "id": "p-001",
            "name": "Wireless Mouse",
            "category": "Electronics",
            "price": 29.99,
            "quantity": 50,
            "description": "Ergonomic optical mouse with USB receiver"
        },
        {
            "id": "p-002",
            "name": "Mechanical Keyboard",
            "category": "Electronics",
            "price": 89.99,
            "quantity": 30,
            "description": "RGB backlit switches"
        },
        {
            "id": "p-003",
            "name": "Yoga Mat",
            "category": "Fitness",
            "price": 24.99,
            "quantity": 60,
            "description": "Non-slip exercise mat"
        },
        {
            "id": "p-004",
            "name": "Blender Pro",
            "category": "Kitchen",
            "price": 49.99,
            "quantity": 20,
            "description": "1000W motor with 6 speeds"
        },
        {
            "id": "p-005",
            "name": "Kitchen Scale",
            "category": "Kitchen",
            "price": 19.99,
            "quantity": 45,
            "description": "Digital precision scale"
        },
    ]
