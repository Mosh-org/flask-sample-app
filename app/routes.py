"""HTTP routes for the items API."""

from __future__ import annotations

from typing import Any, TypedDict

from flask import Blueprint, current_app, request
from flask.typing import ResponseReturnValue

bp = Blueprint("main", __name__)


class Item(TypedDict, total=False):
    """An item stored by the API; arbitrary JSON fields are accepted."""

    name: str


def _items() -> list[Any]:
    """Return the per-app item store.

    Returns:
        The mutable list of stored items.
    """
    items: list[Any] = current_app.extensions["items"]
    return items


@bp.route("/")
def hello() -> str:
    """Return a greeting.

    Returns:
        The greeting text.
    """
    return "Hello, Flask!"


@bp.route("/items", methods=["GET"])
def get_items() -> ResponseReturnValue:
    """List all items.

    Returns:
        JSON object with an ``items`` list.
    """
    return {"items": _items()}


@bp.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id: int) -> ResponseReturnValue:
    """Fetch one item by index.

    Args:
        item_id: Zero-based index of the item.

    Returns:
        The item, or a 404 error payload when the index is out of range.
    """
    items = _items()
    if item_id < len(items):
        return {"item": items[item_id]}
    return {"error": "Item not found"}, 404


@bp.route("/items", methods=["POST"])
def add_item() -> ResponseReturnValue:
    """Append the JSON request body to the item list.

    Returns:
        A confirmation message with status 201.
    """
    item: Item = request.get_json()
    _items().append(item)
    return {"message": "Item added successfully"}, 201
