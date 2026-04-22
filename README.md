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
git clone https://github.com/jasonstation398/COMP8066-Project2-R00234025.git
cd COMP8066-Project2-R00234025
python -m pip install -r requirements.txt
```

> **Note on `pip install`:** Use `python -m pip install` rather than `pip install` directly. If `pip` reports "Requirement already satisfied" but `python run.py` raises `ModuleNotFoundError`, your `pip` and `python` commands are bound to different interpreters (common on macOS with Homebrew + conda). The `python -m pip` form forces the install into the interpreter that's actually running the code.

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

Expected output: **68 tests passed** in under a second.

A full log of the most recent 68-test run is also saved in `test_results.txt` in the repository for reference.

To run specific test modules:

```bash
python -m pytest tests/test_storage.py -v     # Storage module tests (14)
python -m pytest tests/test_search.py -v      # Search module tests (21)
python -m pytest tests/test_validation.py -v  # Validation tests (22)
python -m pytest tests/test_integration.py -v # End-to-end tests (11)
```

## Project Structure

```
COMP8066-Project2-R00234025/
├── run.py                  # Application entry point (port 5001)
├── requirements.txt        # Flask, rapidfuzz, pytest
├── test_results.txt        # Saved output of the 68-test run
├── app/
│   ├── __init__.py         # Flask application factory
│   ├── routes.py           # Blueprint with CRUD + search routes, _find_product helper
│   ├── search.py           # Weighted fuzzy search (threshold 250, exact-token bonus 100)
│   ├── storage.py          # Atomic JSON writes with os.replace, IDs via secrets.token_hex
│   ├── validation.py       # Product validation with multi-error collection + type coercion
│   └── templates/
│       ├── base.html       # Base layout with inline CSS
│       ├── index.html      # Product list with search/filter/sort
│       └── form.html       # Create/edit product form
├── data/
│   └── products.json       # Product data (6 seed products)
└── tests/
    ├── conftest.py         # Shared pytest fixtures
    ├── test_integration.py # End-to-end route tests (11)
    ├── test_search.py      # Search module unit tests (21)
    ├── test_storage.py     # Storage module unit tests (14)
    └── test_validation.py  # Validation module unit tests (22)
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
- `fuzz.ratio` (name only) or `fuzz.partial_ratio` (category, description) — character-level similarity
- `fuzz.token_set_ratio` — word-order-independent matching

The name field uses the stricter `fuzz.ratio` because `partial_ratio` tends to produce inflated scores on short fields, and name is the most important field for relevance.

### Exact-token bonus

Products receive a **+100 point bonus** if the query appears as a whole word (via `\b` regex boundaries) in the name or category. This ensures exact matches rank above fuzzy noise.

### Threshold

Only products scoring **≥250** are returned. This threshold was tuned manually against edge-case queries (see the Debugging Notes section of the report) and filters out spurious partial matches while preserving typo tolerance.

### Examples

| Query | Top Result | Why |
|-------|------------|-----|
| "mouse" | Wireless Mouse | Exact word match in name (+100 bonus) |
| "keybord" | Mechanical Keyboard | Fuzzy match tolerates missing 'a' |
| "yoga" | Yoga Mat | Exact word match in name |
| "computer" | (no results) | Score below threshold, no exact match |

## Requirements

- Python 3.10 or newer
- Flask 3.1
- rapidfuzz 3.14
- pytest 8.3

All pinned versions are in `requirements.txt`. Install with:

```bash
python -m pip install -r requirements.txt
```