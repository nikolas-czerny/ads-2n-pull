from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import jsonify, request

from . import saved_lists


DATA_DIR = Path("data")
SAVED_LISTS_FILE = DATA_DIR / "saved_lists.json"

ALLOWED_TYPES = {"competitors", "countries"}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def ensure_store():
    DATA_DIR.mkdir(exist_ok=True)

    if not SAVED_LISTS_FILE.exists():
        SAVED_LISTS_FILE.write_text("[]", encoding="utf-8")


def load_lists():
    ensure_store()

    try:
        return json.loads(SAVED_LISTS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_lists(items):
    ensure_store()
    SAVED_LISTS_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def parse_items(value):
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]

    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]

    return []


def normalize_payload(data, existing=None):
    if not isinstance(data, dict):
        raise ValueError("Request body must be JSON.")

    list_type = str(data.get("type", "")).strip()
    name = str(data.get("name", "")).strip()
    items = parse_items(data.get("items"))

    if list_type not in ALLOWED_TYPES:
        raise ValueError("Invalid list type.")

    if not name:
        raise ValueError("List name is required.")

    if not items:
        raise ValueError("List cannot be empty.")

    if list_type == "countries":
        items = [item.upper() for item in items]

        for item in items:
            if len(item) != 2:
                raise ValueError(f"Invalid country code: {item}")

    # remove duplicates, keep order
    seen = set()
    unique_items = []

    for item in items:
        key = item.lower() if list_type == "competitors" else item.upper()

        if key in seen:
            continue

        seen.add(key)
        unique_items.append(item)

    return {
        "id": existing["id"] if existing else str(uuid.uuid4()),
        "type": list_type,
        "name": name,
        "items": unique_items,
        "created_at": existing["created_at"] if existing else now_iso(),
        "updated_at": now_iso(),
    }


@saved_lists.get("")
def list_saved_lists():
    list_type = request.args.get("type")
    items = load_lists()

    if list_type:
        items = [item for item in items if item.get("type") == list_type]

    return jsonify({
        "ok": True,
        "count": len(items),
        "data": items,
    })


@saved_lists.post("")
def create_saved_list():
    try:
        data = request.get_json(force=True)
        items = load_lists()
        saved_list = normalize_payload(data)

        duplicate = any(
            item["type"] == saved_list["type"]
            and item["name"].lower() == saved_list["name"].lower()
            for item in items
        )

        if duplicate:
            raise ValueError("List with this name already exists.")

        items.append(saved_list)
        save_lists(items)

        return jsonify({
            "ok": True,
            "data": saved_list,
        }), 201

    except ValueError as e:
        return jsonify({
            "ok": False,
            "error": str(e),
        }), 400


@saved_lists.put("/<list_id>")
def update_saved_list(list_id):
    try:
        data = request.get_json(force=True)
        items = load_lists()

        index = next((i for i, item in enumerate(items) if item["id"] == list_id), None)

        if index is None:
            return jsonify({
                "ok": False,
                "error": "Saved list not found.",
            }), 404

        updated = normalize_payload(data, existing=items[index])

        for item in items:
            if item["id"] == list_id:
                continue

            if item["type"] == updated["type"] and item["name"].lower() == updated["name"].lower():
                raise ValueError("List with this name already exists.")

        items[index] = updated
        save_lists(items)

        return jsonify({
            "ok": True,
            "data": updated,
        })

    except ValueError as e:
        return jsonify({
            "ok": False,
            "error": str(e),
        }), 400


@saved_lists.delete("/<list_id>")
def delete_saved_list(list_id):
    items = load_lists()
    next_items = [item for item in items if item["id"] != list_id]

    if len(next_items) == len(items):
        return jsonify({
            "ok": False,
            "error": "Saved list not found.",
        }), 404

    save_lists(next_items)

    return jsonify({
        "ok": True,
        "deleted_id": list_id,
    })