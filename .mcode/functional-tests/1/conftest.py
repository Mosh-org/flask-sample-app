"""Shared fixtures for the milestone 1 functional tests.

The tests run against an already running server (``python run.py``).
Items live in process memory and there is no delete endpoint, so tests never
assume an empty list: they compare against the list they read first and use
unique names. Records they add disappear when the server is restarted.
"""
import os
import uuid

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", f"http://localhost:{os.environ.get('PORT', '5001')}")
TIMEOUT = 10


def show(response):
    """Print the raw response so it can be recorded verbatim (pytest -s)."""
    print(
        f"\nREQUEST BODY {response.request.body!r}"
        f"\nRESPONSE {response.request.method} {response.request.path_url} -> "
        f"{response.status_code} {response.headers.get('Content-Type')!r} {response.text!r}"
    )
    return response


def list_items():
    response = requests.get(f"{BASE_URL}/items", timeout=TIMEOUT)
    assert response.status_code == 200
    return response.json()["items"]


def add_item(payload):
    response = show(requests.post(f"{BASE_URL}/items", json=payload, timeout=TIMEOUT))
    assert response.status_code == 201
    assert response.json() == {"message": "Item added successfully"}


@pytest.fixture(scope="session", autouse=True)
def server_is_up():
    # Probe the root route so that a broken /health shows up as a test failure.
    requests.get(f"{BASE_URL}/", timeout=TIMEOUT).raise_for_status()


@pytest.fixture
def item_name():
    return f"ftrun_{uuid.uuid4().hex[:8]}"
