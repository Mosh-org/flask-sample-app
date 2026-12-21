# tests/conftest.py

from collections.abc import Iterator

import pytest
from flask.testing import FlaskClient

from app import app, routes


@pytest.fixture(autouse=True)
def reset_items() -> Iterator[None]:
    """Clear the module-level items list before and after every test."""
    routes.items.clear()
    yield
    routes.items.clear()


@pytest.fixture
def client() -> FlaskClient:
    app.config["TESTING"] = True
    return app.test_client()
