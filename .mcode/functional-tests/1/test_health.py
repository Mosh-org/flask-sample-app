"""GET /health: liveness endpoint."""


def allowed_methods(response):
    return {m.strip() for m in response.headers["Allow"].split(",")}


def test_health_returns_ok_json(http):
    response = http("GET", "/health")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_health_unchanged_after_items_are_added(http, unique_item):
    assert http("POST", "/items", evidence=False, json=unique_item).status_code == 201
    for _ in range(3):
        response = http("GET", "/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


def test_health_ignores_query_string(http):
    response = http("GET", "/health?verbose=1&status=down")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_head(http):
    get = http("GET", "/health", evidence=False)
    response = http("HEAD", "/health")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.headers["Content-Length"] == get.headers["Content-Length"]
    assert response.content == b""


def test_health_options(http):
    response = http("OPTIONS", "/health")
    assert response.status_code == 200
    assert allowed_methods(response) == {"GET", "HEAD", "OPTIONS"}


def assert_method_not_allowed(response):
    assert response.status_code == 405
    assert allowed_methods(response) == {"GET", "HEAD", "OPTIONS"}


def test_health_post_not_allowed(http):
    assert_method_not_allowed(http("POST", "/health", json={"status": "down"}))


def test_health_put_not_allowed(http):
    assert_method_not_allowed(http("PUT", "/health", json={"status": "down"}))


def test_health_patch_not_allowed(http):
    assert_method_not_allowed(http("PATCH", "/health", json={"status": "down"}))


def test_health_delete_not_allowed(http):
    assert_method_not_allowed(http("DELETE", "/health"))


def test_health_trailing_slash_not_found(http):
    assert http("GET", "/health/").status_code == 404
