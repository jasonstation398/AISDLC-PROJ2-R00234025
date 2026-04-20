"""Routes for Product Catalogue blueprint."""

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
    abort,
)

from app.storage import load_products, save_products, new_product_id
from app.search import (
    search_products,
    filter_by_category,
    sort_products,
    unique_categories,
)
from app.validation import validate_product


catalogue = Blueprint("catalogue", __name__, template_folder="templates")


def _get_data_file() -> str:
    """Get data file path from app config."""
    return current_app.config["DATA_FILE"]


def _find_product(products: list[dict], product_id: str) -> dict | None:
    """Find product by ID."""
    for p in products:
        if p.get("id") == product_id:
            return p
    return None


@catalogue.route("/")
def index():
    """List products with search, filter, and sort."""
    products = load_products(_get_data_file())

    # Get query parameters
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sort_by = request.args.get("sort", "").strip()
    sort_dir = request.args.get("dir", "").strip()

    # Apply search (if query provided)
    if q:
        products = search_products(products, q)  # uses tuned default min_score=250

    # Apply category filter
    if category:
        products = filter_by_category(products, category)

    # Apply sort
    if sort_by in {"name", "price", "quantity", "category"}:
        descending = sort_dir == "desc"
        products = sort_products(products, sort_by, descending)

    # Get all categories for filter dropdown
    all_products = load_products(_get_data_file())
    categories = unique_categories(all_products)

    return render_template(
        "index.html",
        products=products,
        categories=categories,
        q=q,
        selected_category=category,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@catalogue.route("/products/new", methods=["GET"])
def new_product_form():
    """Show blank product form."""
    return render_template("form.html", product=None, errors=[])


@catalogue.route("/products/new", methods=["POST"])
def create_product():
    """Validate and create new product."""
    product = {
        "name": request.form.get("name", "").strip(),
        "category": request.form.get("category", "").strip(),
        "price": request.form.get("price", "").strip(),
        "quantity": request.form.get("quantity", "").strip(),
        "description": request.form.get("description", "").strip(),
    }

    errors = validate_product(product)

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("form.html", product=product, errors=errors), 400

    # Assign ID and save
    product["id"] = new_product_id()
    products = load_products(_get_data_file())
    products.append(product)
    save_products(products, _get_data_file())

    flash(f"Product '{product['name']}' created successfully.", "success")
    return redirect(url_for("catalogue.index"))


@catalogue.route("/products/<product_id>/edit", methods=["GET"])
def edit_product_form(product_id: str):
    """Show populated product form."""
    products = load_products(_get_data_file())
    product = _find_product(products, product_id)

    if product is None:
        abort(404)

    return render_template("form.html", product=product, errors=[])


@catalogue.route("/products/<product_id>/edit", methods=["POST"])
def update_product(product_id: str):
    """Validate and update existing product."""
    products = load_products(_get_data_file())
    product = _find_product(products, product_id)

    if product is None:
        abort(404)

    # Update fields from form
    updated = {
        "id": product_id,
        "name": request.form.get("name", "").strip(),
        "category": request.form.get("category", "").strip(),
        "price": request.form.get("price", "").strip(),
        "quantity": request.form.get("quantity", "").strip(),
        "description": request.form.get("description", "").strip(),
    }

    errors = validate_product(updated)

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("form.html", product=updated, errors=errors), 400

    # Replace product in list
    for i, p in enumerate(products):
        if p.get("id") == product_id:
            products[i] = updated
            break

    save_products(products, _get_data_file())

    flash(f"Product '{updated['name']}' updated successfully.", "success")
    return redirect(url_for("catalogue.index"))


@catalogue.route("/products/<product_id>/delete", methods=["POST"])
def delete_product(product_id: str):
    """Delete product."""
    products = load_products(_get_data_file())
    product = _find_product(products, product_id)

    if product is None:
        abort(404)

    products = [p for p in products if p.get("id") != product_id]
    save_products(products, _get_data_file())

    flash(f"Product '{product['name']}' deleted.", "success")
    return redirect(url_for("catalogue.index"))
