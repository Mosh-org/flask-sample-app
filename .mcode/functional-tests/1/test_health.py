"""GET /health: liveness endpoint added by this milestone."""
import requests

from conftest import BASE_URL, TIMEOUT, list_items, show


def assert_healthy(response):
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.json() == {"status": "ok"}


class TestHealth:
    def test_health_returns_exact_json(self):
        assert_healthy(show(requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)))

    def test_health_needs_no_authentication(self):
        session = requests.Session()
        session.trust_env = False  # no netrc credentials
        assert_healthy(show(session.get(f"{BASE_URL}/health", timeout=TIMEOUT)))
        assert_healthy(show(session.get(
            f"{BASE_URL}/health",
            headers={"Authorization": "Bearer not-a-real-token"},
            timeout=TIMEOUT,
        )))

    def test_health_leaves_items_untouched(self, item_name):
        created = requests.post(f"{BASE_URL}/items", json={"name": item_name}, timeout=TIMEOUT)
        assert created.status_code == 201
        before = list_items()

        for _ in range(3):
            assert_healthy(show(requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)))

        assert list_items() == before

    def test_health_rejects_post(self):
        before = list_items()
        response = show(requests.post(f"{BASE_URL}/health", json={"name": "x"}, timeout=TIMEOUT))
        assert response.status_code == 405
        assert list_items() == before
