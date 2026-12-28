"""Shared fixtures for the milestone 1 functional tests.

The tests run against a live server (``python run.py``) on PORT, default 5001.
When FT_EVIDENCE_DIR is set, the response under test is saved there.
"""
import os
import uuid

import pytest
import requests

BASE_URL = f"http://localhost:{os.environ.get('PORT', '5001')}"


@pytest.fixture(autouse=True)
def server_is_up():
    """Fail fast if the app is not reachable."""
    assert requests.get(f"{BASE_URL}/", timeout=5).status_code == 200


@pytest.fixture
def http(request):
    """Send a request to the app and save the response as evidence.

    The last call made with ``evidence=True`` (the default) is the one saved.
    """

    def send(method, path, evidence=True, **kwargs):
        response = requests.request(method, f"{BASE_URL}{path}", timeout=10, **kwargs)
        directory = os.environ.get("FT_EVIDENCE_DIR")
        if directory and evidence:
            os.makedirs(directory, exist_ok=True)
            body = response.text
            if method in ("HEAD", "OPTIONS"):
                head = "".join(f"{k}: {v}\n" for k, v in response.headers.items())
                body = f"HTTP {response.status_code}\n{head}\n{response.text}"
            base = os.path.join(directory, request.node.name)
            for suffix, value in (
                ("status", str(response.status_code)),
                ("body", body),
                ("ms", f"{response.elapsed.total_seconds() * 1000:.1f}"),
                ("path", path),
                ("request", response.request.body or ""),
            ):
                if isinstance(value, bytes):
                    value = value.decode("utf-8")
                with open(f"{base}.{suffix}", "w", encoding="utf-8") as handle:
                    handle.write(value)
        return response

    return send


@pytest.fixture
def unique_item():
    """An item no earlier run can have added.

    The app has no delete endpoint, so items stay in memory until the server
    stops. A unique name keeps reruns independent of each other.
    """
    return {"name": f"ftrun_{uuid.uuid4().hex[:8]}"}
