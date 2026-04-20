"""Product validation module for Product Catalogue."""

MAX_NAME_LENGTH = 200
MAX_CATEGORY_LENGTH = 100


def validate_product(product: dict) -> list[str]:
    """
    Validate product dict, return list of error messages.

    Performs type coercion for price (str -> float) and quantity (str -> int).
    Mutates product dict in-place on successful coercion.
    """
    errors = []

    # --- Required field: name ---
    name = product.get("name")
    if name is None:
        errors.append("name is required")
    elif not isinstance(name, str):
        errors.append("name must be a string")
    elif name == "":
        errors.append("name cannot be empty")
    elif len(name) > MAX_NAME_LENGTH:
        errors.append(f"name must be <= {MAX_NAME_LENGTH} characters")

    # --- Required field: category ---
    category = product.get("category")
    if category is None:
        errors.append("category is required")
    elif not isinstance(category, str):
        errors.append("category must be a string")
    elif category == "":
        errors.append("category cannot be empty")
    elif len(category) > MAX_CATEGORY_LENGTH:
        errors.append(f"category must be <= {MAX_CATEGORY_LENGTH} characters")

    # --- Required field: price (with coercion) ---
    price = product.get("price")
    if price is None:
        errors.append("price is required")
    else:
        # Attempt coercion if string
        if isinstance(price, str):
            try:
                price = float(price)
                product["price"] = price
            except ValueError:
                errors.append("price must be a valid number")
                price = None

        if price is not None:
            if not isinstance(price, (int, float)):
                errors.append("price must be a valid number")
            elif price < 0:
                errors.append("price must be >= 0")

    # --- Required field: quantity (with coercion) ---
    quantity = product.get("quantity")
    if quantity is None:
        errors.append("quantity is required")
    else:
        # Attempt coercion if string
        if isinstance(quantity, str):
            try:
                quantity = int(quantity)
                product["quantity"] = quantity
            except ValueError:
                errors.append("quantity must be a valid integer")
                quantity = None

        if quantity is not None:
            if not isinstance(quantity, int):
                errors.append("quantity must be a valid integer")
            elif quantity < 0:
                errors.append("quantity must be >= 0")

    return errors
