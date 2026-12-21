import requests

BASE = "http://127.0.0.1:5071"


def test_health_ok():
    r = requests.get(f"{BASE}/health", timeout=10)
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_health_content_type_json():
    r = requests.get(f"{BASE}/health", timeout=10)
    assert "application/json" in r.headers["Content-Type"]


def test_health_post_not_allowed():
    r = requests.post(f"{BASE}/health", timeout=10)
    assert r.status_code == 405


def test_root():
    r = requests.get(f"{BASE}/", timeout=10)
    assert r.status_code == 200
    assert r.text == "Hello, Flask!"


def test_items_post_then_get():
    r = requests.post(f"{BASE}/items", json={"name": "ftrun_item"}, timeout=10)
    assert r.status_code == 201
    assert r.json() == {"message": "Item added successfully"}
    r = requests.get(f"{BASE}/items", timeout=10)
    assert r.status_code == 200
    assert {"name": "ftrun_item"} in r.json()["items"]


def test_item_by_id():
    requests.post(f"{BASE}/items", json={"name": "ftrun_item2"}, timeout=10)
    items = requests.get(f"{BASE}/items", timeout=10).json()["items"]
    idx = items.index({"name": "ftrun_item2"})
    r = requests.get(f"{BASE}/items/{idx}", timeout=10)
    assert r.status_code == 200
    assert r.json() == {"item": {"name": "ftrun_item2"}}


def test_item_not_found():
    r = requests.get(f"{BASE}/items/99999", timeout=10)
    assert r.status_code == 404
    assert r.json() == {"error": "Item not found"}
