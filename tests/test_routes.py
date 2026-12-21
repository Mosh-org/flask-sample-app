# tests/test_routes.py

from typing import Any

from flask.testing import FlaskClient

ADDED = {'message': 'Item added successfully'}


class TestHello:
    def test_greeting(self, client: FlaskClient) -> None:
        response = client.get('/')
        assert response.status_code == 200
        assert response.text == "Hello, Flask!"
        assert response.headers['Content-Type'] == 'text/html; charset=utf-8'


class TestGetItems:
    def test_empty(self, client: FlaskClient) -> None:
        response = client.get('/items')
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'application/json'
        assert response.get_json() == {'items': []}

    def test_after_adding(self, client: FlaskClient) -> None:
        client.post('/items', json={'name': 'a', 'value': 42})
        client.post('/items', json={'name': 'b'})
        response = client.get('/items')
        assert response.get_json() == {'items': [{'name': 'a', 'value': 42}, {'name': 'b'}]}


class TestGetItem:
    def test_valid(self, client: FlaskClient) -> None:
        client.post('/items', json={'name': 'first'})
        client.post('/items', json={'name': 'second'})
        response = client.get('/items/1')
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'application/json'
        assert response.get_json() == {'item': {'name': 'second'}}

    def test_out_of_range(self, client: FlaskClient) -> None:
        response = client.get('/items/0')
        assert response.status_code == 404
        assert response.get_json() == {'error': 'Item not found'}

    def test_negative_id_is_404(self, client: FlaskClient) -> None:
        client.post('/items', json={'name': 'first'})
        response = client.get('/items/-1')
        assert response.status_code == 404


class TestAddItem:
    def test_valid(self, client: FlaskClient) -> None:
        response = client.post('/items', json={'name': 'test_item', 'description': 'A test item'})
        assert response.status_code == 201
        assert response.get_json() == ADDED

    def test_empty_object(self, client: FlaskClient) -> None:
        response = client.post('/items', json={})
        assert response.status_code == 201
        assert response.get_json() == ADDED
        assert client.get('/items').get_json() == {'items': [{}]}

    def test_nested_data(self, client: FlaskClient) -> None:
        complex_item: dict[str, Any] = {
            'name': 'complex_item',
            'metadata': {'tags': ['tag1', 'tag2'], 'settings': {'enabled': True, 'count': 5}},
            'numbers': [1, 2, 3, 4, 5],
        }
        assert client.post('/items', json=complex_item).status_code == 201
        assert client.get('/items/0').get_json() == {'item': complex_item}

    def test_non_json_body(self, client: FlaskClient) -> None:
        response = client.post('/items', data='not json', content_type='text/plain')
        assert response.status_code == 415
        assert client.get('/items').get_json() == {'items': []}

    def test_full_workflow(self, client: FlaskClient) -> None:
        for step in (1, 2):
            assert client.post('/items', json={'name': f'w{step}', 'step': step}).status_code == 201
        assert client.get('/items/0').get_json() == {'item': {'name': 'w1', 'step': 1}}
        assert client.get('/items/1').get_json() == {'item': {'name': 'w2', 'step': 2}}


class TestUnknown:
    def test_unknown_route(self, client: FlaskClient) -> None:
        assert client.get('/nonexistent').status_code == 404

    def test_method_not_allowed(self, client: FlaskClient) -> None:
        assert client.delete('/items').status_code == 405
        assert client.post('/').status_code == 405
