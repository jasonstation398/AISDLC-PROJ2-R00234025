# Product Catalogue

A local Flask web application for managing a product catalogue with fuzzy search, built for COMP8066 Project 2.

## Features

- **CRUD operations** — Create, read, update, and delete products
- **Fuzzy search** — Typo-tolerant search using rapidfuzz (e.g., "keybord" finds "Mechanical Keyboard")
- **Category filter** — Filter products by category (case-insensitive)
- **Sorting** — Sort by name, price, quantity, or category (ascending/descending)
- **JSON persistence** — Atomic writes to local JSON file (no database required)
- **Input validation** — Server-side validation with type coercion and error collection
- **Test suite** — 68 unit and integration tests with pytest

## Quick Start

### 1. Clone and install dependencies

```bash
git clone <repo-url>
cd AISDLC2
pip install flask rapidfuzz pytest
```

### 2. Run the application

```bash
python run.py
```

### 3. Open in browser

```
http://127.0.0.1:5001/
```

> **macOS Note:** This app runs on port 5001 instead of 5000 because macOS Monterey+ binds AirPlay Receiver to port 5000 by default.

## Running Tests

```bash
python -m pytest -v
```

Expected output: **68 tests passed**.

To run specific test modules:

```bash
python -m pytest tests/test_search.py -v      # Search module tests
python -m pytest tests/test_validation.py -v  # Validation tests
python -m pytest tests/test_integration.py -v # End-to-end tests
```

## Project Structure

```
AISDLC2/
├── run.py                  # Application entry point (port 5001)
├── app/
│   ├── __init__.py         # Flask factory (create_app)
│   ├── routes.py           # Blueprint with CRUD + search routes
│   ├── search.py           # Fuzzy search with weighted scoring
│   ├── storage.py          # JSON load/save with atomic writes
│   ├── validation.py       # Product validation and type coercion
│   └── templates/
│       ├── base.html       # Base layout with inline CSS
│       ├── index.html      # Product list with search/filter/sort
│       └── form.html       # Create/edit product form
├── data/
│   └── products.json       # Product data (6 seed products)
└── tests/
    ├── conftest.py         # Shared pytest fixtures
    ├── test_integration.py # End-to-end route tests
    ├── test_search.py      # Search module unit tests
    ├── test_storage.py     # Storage module unit tests
    └── test_validation.py  # Validation module unit tests
```

## How Fuzzy Search Works

The search uses a **weighted multi-field scoring** algorithm:

```
score = 3 × match(query, name)
      + 2 × match(query, category)
      + 1 × match(query, description)
      + exact_token_bonus
```

### Matching algorithm

Each field is scored using the **best of**:
- `fuzz.ratio` or `fuzz.partial_ratio` — character-level similarity
- `fuzz.token_set_ratio` — word-order-independent matching

### Exact-token bonus

Products receive a **+100 point bonus** if the query appears as a whole word in the name or category. This ensures exact matches rank above fuzzy noise.

### Threshold

Only products scoring **≥250** are returned. This filters out spurious partial matches while preserving typo tolerance.

### Examples

| Query | Top Result | Why |
|-------|------------|-----|
| "mouse" | Wireless Mouse | Exact word match in name (+100 bonus) |
| "keybord" | Mechanical Keyboard | Fuzzy match tolerates missing 'a' |
| "yoga" | Yoga Mat | Exact word match in name |
| "computer" | (no results) | Score below threshold, no exact match |

## Requirements

- Python 3.10+
- Flask
- rapidfuzz
- pytest (for running tests)

Install all dependencies:

```bash
pip install flask rapidfuzz pytest
```
