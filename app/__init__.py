"""Flask application factory for Product Catalogue."""

from flask import Flask


def create_app(data_file: str | None = None) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        data_file: Path to products JSON file. Defaults to data/products.json.

    Returns:
        Configured Flask application.
    """
    app = Flask(__name__)
    app.secret_key = "dev-secret-key-change-in-production"

    # Store data file path in config
    app.config["DATA_FILE"] = data_file or "data/products.json"

    # Register blueprint
    from app.routes import catalogue
    app.register_blueprint(catalogue)

    return app
