"""Routes that existed before the milestone must behave as before.

The item list is shared for the life of the server process, so no test assumes
it is empty or assumes a fixed index.
"""


def list_items(http):
    response = http("GET", "/items", evidence=False)
    assert response.status_code == 200
    return response.json()["items"]


def add_item(http, item, **kwargs):
    response = http("POST", "/items", json=item, **kwargs)
    assert response.status_code == 201
    assert response.json() == {"message": "Item added successfully"}


def test_root_greeting(http):
    response = http("GET", "/")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/html; charset=utf-8"
    assert response.text == "Hello, Flask!"


def test_list_items(http, unique_item):
    add_item(http, unique_item, evidence=False)
    response = http("GET", "/items")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert set(response.json()) == {"items"}
    assert response.json()["items"][-1] == unique_item


def test_post_item_appends(http, unique_item):
    before = list_items(http)
    add_item(http, unique_item)
    assert list_items(http) == before + [unique_item]


def test_get_item_by_index(http, unique_item):
    index = len(list_items(http))
    add_item(http, unique_item, evidence=False)
    response = http("GET", f"/items/{index}")
    assert response.status_code == 200
    assert response.json() == {"item": unique_item}


def test_get_item_out_of_range(http):
    index = len(list_items(http))
    response = http("GET", f"/items/{index}")
    assert response.status_code == 404
    assert response.json() == {"error": "Item not found"}


def test_get_item_non_integer_id(http):
    assert http("GET", "/items/abc").status_code == 404


def test_get_item_negative_id(http):
    assert http("GET", "/items/-1").status_code == 404


def test_post_item_malformed_json(http):
    before = list_items(http)
    response = http(
        "POST", "/items", data="{not json", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    assert list_items(http) == before


def test_post_item_non_json_content_type(http):
    before = list_items(http)
    response = http("POST", "/items", data="name=x", headers={"Content-Type": "text/plain"})
    assert response.status_code == 415
    assert list_items(http) == before


def test_items_delete_not_allowed(http):
    response = http("DELETE", "/items")
    assert response.status_code == 405
