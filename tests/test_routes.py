"""Tests for the HTTP routes."""

from __future__ import annotations

from flask import Flask
from flask.testing import FlaskClient

from app import create_app


def test_hello(client: FlaskClient) -> None:
    """GET / returns the greeting."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_data(as_text=True) == "Hello, Flask!"


def test_list_empty(client: FlaskClient) -> None:
    """GET /items on a fresh store returns an empty list."""
    response = client.get("/items")
    assert response.status_code == 200
    assert response.get_json() == {"items": []}


def test_add_and_get_item(client: FlaskClient) -> None:
    """POST then GET round-trips an item."""
    response = client.post("/items", json={"name": "item1"})
    assert response.status_code == 201
    assert response.get_json() == {"message": "Item added successfully"}
    assert client.get("/items/0").get_json() == {"item": {"name": "item1"}}
    assert client.get("/items").get_json() == {"items": [{"name": "item1"}]}


def test_get_missing_item(client: FlaskClient) -> None:
    """GET of an out-of-range index returns 404 JSON."""
    response = client.get("/items/1")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Item not found"}


def test_negative_id_not_routed(client: FlaskClient) -> None:
    """Negative ids do not match the int converter and return 404."""
    assert client.get("/items/-1").status_code == 404


def test_non_json_body_rejected(client: FlaskClient) -> None:
    """A non-JSON body is rejected with 415 and stores nothing."""
    response = client.post("/items", data="plain", content_type="text/plain")
    assert response.status_code == 415
    assert client.get("/items").get_json() == {"items": []}


def test_malformed_json_rejected(client: FlaskClient) -> None:
    """Invalid JSON with a JSON content type returns 400."""
    response = client.post("/items", data="{bad", content_type="application/json")
    assert response.status_code == 400


def test_store_isolated_between_apps(app: Flask, client: FlaskClient) -> None:
    """Each app instance has its own store."""
    client.post("/items", json={"a": 1})
    other = create_app(app.extensions["app_config"])
    assert other.test_client().get("/items").get_json() == {"items": []}
