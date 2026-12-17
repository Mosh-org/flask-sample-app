import os
import requests

BASE = "http://localhost:" + os.environ.get("PORT", "5001")
T = 10


def test_health_ok():
    r = requests.get(BASE + "/health", timeout=T)
    assert r.status_code == 200
    assert r.headers["Content-Type"].startswith("application/json")
    assert r.json() == {"status": "ok"}


def test_health_post_not_allowed():
    assert requests.post(BASE + "/health", timeout=T).status_code == 405


def test_root():
    r = requests.get(BASE + "/", timeout=T)
    assert r.status_code == 200
    assert r.text == "Hello, Flask!"


def test_items_list():
    r = requests.get(BASE + "/items", timeout=T)
    assert r.status_code == 200
    assert isinstance(r.json()["items"], list)


def test_items_create_and_get():
    before = len(requests.get(BASE + "/items", timeout=T).json()["items"])
    p = {"name": "ftrun_widget"}
    r = requests.post(BASE + "/items", json=p, timeout=T)
    assert r.status_code == 201
    assert r.json() == {"message": "Item added successfully"}
    g = requests.get(BASE + "/items/%d" % before, timeout=T)
    assert g.status_code == 200
    assert g.json() == {"item": p}


def test_item_not_found():
    r = requests.get(BASE + "/items/999999", timeout=T)
    assert r.status_code == 404
    assert r.json() == {"error": "Item not found"}
