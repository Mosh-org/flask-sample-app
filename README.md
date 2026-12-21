# Flask Sample App

A small Flask application exposing a REST API for an in-memory list of items. It is fully type-annotated (checked with `mypy --strict`) and tested with pytest using the Flask test client.

## Project Structure

- `app/`: Flask application (`__init__.py`) and routes (`routes.py`).
- `tests/`: pytest suite (`conftest.py` fixtures, `test_app.py`, `test_routes.py`).
- `run.py`: starts the development server.
- `compile_all.py`: byte-compiles all project Python files to check for syntax errors.
- `requirements.txt` / `requirements-dev.txt`: runtime and development dependencies.

## Getting Started

```bash
git clone <repository_url>
cd flask-sample-app
python -m venv venv
source venv/bin/activate  # On Windows, use venv\Scripts\activate
pip install -r requirements-dev.txt   # use requirements.txt for runtime only
python run.py
```

The app listens on [http://localhost:5001](http://localhost:5001). Set the `PORT` environment variable to change the port.

## API

Items are stored in memory and are lost when the server restarts.

### `GET /`

Returns a greeting.

- **Response:** `200`, `text/html`, body `Hello, Flask!`

```bash
curl http://localhost:5001/
```

### `GET /items`

Returns all items.

- **Response:** `200`, `{"items": [...]}`

```bash
curl http://localhost:5001/items
```

### `GET /items/<item_id>`

Returns the item at position `item_id` in the list.

- **Response:** `200`, `{"item": {...}}`
- **Not found:** `404`, `{"error": "Item not found"}` when `item_id` is beyond the end of the list. Negative ids (`/items/-1`) do not match the `<int:item_id>` route and also return Flask's standard `404`.

```bash
curl http://localhost:5001/items/0
```

### `POST /items`

Appends the JSON body to the list.

- **Request:** a JSON body with `Content-Type: application/json`
- **Response:** `201`, `{"message": "Item added successfully"}`
- **Non-JSON body:** Flask rejects the request with `415 Unsupported Media Type`.

```bash
curl -X POST http://localhost:5001/items \
  -H "Content-Type: application/json" \
  -d '{"name": "item1"}'
```

Unknown routes return `404`; unsupported methods on known routes (e.g. `DELETE /items`) return `405`.

### Known quirks

These are current behavior and are documented rather than changed:

- The `POST /items` body is **not validated**: any JSON value (including `{}`) is stored as-is.
- `/items/<id>` is a **list index**, not a stable identifier: ids shift only by appending, and there is no item `id` field.

## Testing

```bash
pytest                # run the suite
pytest --cov=app      # with coverage
mypy --strict app tests run.py compile_all.py
```

An autouse fixture in `tests/conftest.py` clears the module-level `items` list around every test, so tests are order-independent.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

- Pan Luo
