"""Pre-existing routes must behave as they did before this milestone."""
import requests

from conftest import BASE_URL, TIMEOUT, list_items, show


def add_item(payload):
    response = show(requests.post(f"{BASE_URL}/items", json=payload, timeout=TIMEOUT))
    assert response.status_code == 201
    assert response.json() == {"message": "Item added successfully"}


class TestHello:
    def test_hello_returns_greeting(self):
        response = show(requests.get(f"{BASE_URL}/", timeout=TIMEOUT))
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "text/html; charset=utf-8"
        assert response.text == "Hello, Flask!"


class TestListItems:
    def test_get_items_returns_list(self):
        response = show(requests.get(f"{BASE_URL}/items", timeout=TIMEOUT))
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "application/json"
        assert set(response.json()) == {"items"}
        assert isinstance(response.json()["items"], list)


class TestAddItem:
    def test_post_item_appends_to_list(self, item_name):
        before = list_items()
        payload = {"name": item_name, "tags": ["a", "b"], "count": 2}
        add_item(payload)
        assert list_items() == before + [payload]

    def test_post_malformed_json_is_rejected(self):
        before = list_items()
        response = show(requests.post(
            f"{BASE_URL}/items",
            data="{not json",
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT,
        ))
        assert response.status_code == 400
        assert list_items() == before

    def test_post_non_json_content_type_is_rejected(self):
        before = list_items()
        response = show(requests.post(
            f"{BASE_URL}/items",
            data="name=x",
            headers={"Content-Type": "text/plain"},
            timeout=TIMEOUT,
        ))
        assert response.status_code == 415
        assert list_items() == before


class TestGetItem:
    def test_get_item_by_index(self, item_name):
        index = len(list_items())
        add_item({"name": item_name})
        response = show(requests.get(f"{BASE_URL}/items/{index}", timeout=TIMEOUT))
        assert response.status_code == 200
        assert response.json() == {"item": {"name": item_name}}

    def test_get_item_out_of_range_returns_404(self):
        index = len(list_items())  # first index past the end
        response = show(requests.get(f"{BASE_URL}/items/{index}", timeout=TIMEOUT))
        assert response.status_code == 404
        assert response.json() == {"error": "Item not found"}

    def test_get_item_negative_id_returns_404(self):
        response = show(requests.get(f"{BASE_URL}/items/-1", timeout=TIMEOUT))
        assert response.status_code == 404

    def test_get_item_non_integer_id_returns_404(self):
        response = show(requests.get(f"{BASE_URL}/items/abc", timeout=TIMEOUT))
        assert response.status_code == 404
