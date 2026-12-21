"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import Config, create_app


@pytest.fixture
def app(tmp_path: Path) -> Flask:
    """Create a fresh app with an empty item store and a temp log dir.

    Args:
        tmp_path: Per-test temporary directory.

    Returns:
        A new Flask application.
    """
    return create_app(Config(log_dir=tmp_path / "logs"))


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """Return a test client bound to the fresh app.

    Args:
        app: The per-test application.

    Returns:
        A Flask test client.
    """
    return app.test_client()
