# app/routes.py

from typing import Any

from flask import request

from app import app

items: list[dict[str, Any]] = []


@app.route('/')
def hello() -> str:
    return "Hello, Flask!"


@app.route('/items', methods=['GET'])
def get_items() -> dict[str, Any]:
    return {'items': items}


@app.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id: int) -> dict[str, Any] | tuple[dict[str, Any], int]:
    if item_id < len(items):
        return {'item': items[item_id]}
    else:
        return {'error': 'Item not found'}, 404


@app.route('/items', methods=['POST'])
def add_item() -> tuple[dict[str, Any], int]:
    item: dict[str, Any] = request.get_json()
    items.append(item)
    return {'message': 'Item added successfully'}, 201
