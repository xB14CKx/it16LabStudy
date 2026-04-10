import json
import os
import threading
import uuid
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
DETAILS_FILE = os.path.join(DATA_DIR, "details.json")

_lock = threading.RLock()


def _ensure_data_file(path):
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump([], f)


def _read_json(path):
    _ensure_data_file(path)
    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = []
    if not isinstance(data, list):
        return []
    return data


def _write_json(path, data):
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(temp_path, path)


def list_users():
    with _lock:
        return _read_json(USERS_FILE)


def list_details():
    with _lock:
        return _read_json(DETAILS_FILE)


def find_user_by_username(username):
    username_lower = username.lower()
    for user in list_users():
        if user.get("username", "").lower() == username_lower:
            return user
    return None


def find_user_by_id(user_id):
    for user in list_users():
        if user.get("id") == user_id:
            return user
    return None


def create_user(username, password_hash):
    with _lock:
        users = _read_json(USERS_FILE)
        user = {
            "id": str(uuid.uuid4()),
            "username": username,
            "password_hash": password_hash,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        users.append(user)
        _write_json(USERS_FILE, users)
        return user


def get_user_details(owner_id):
    return [d for d in list_details() if d.get("owner_id") == owner_id]


def find_detail(detail_id):
    for detail in list_details():
        if detail.get("id") == detail_id:
            return detail
    return None


def create_detail(owner_id, title, message):
    with _lock:
        details = _read_json(DETAILS_FILE)
        now = datetime.now(timezone.utc).isoformat()
        detail = {
            "id": str(uuid.uuid4()),
            "owner_id": owner_id,
            "title": title,
            "message": message,
            "created_at": now,
            "updated_at": now,
        }
        details.append(detail)
        _write_json(DETAILS_FILE, details)
        return detail


def update_detail(detail_id, owner_id, title, message):
    with _lock:
        details = _read_json(DETAILS_FILE)
        updated = False
        for detail in details:
            if detail.get("id") == detail_id and detail.get("owner_id") == owner_id:
                detail["title"] = title
                detail["message"] = message
                detail["updated_at"] = datetime.now(timezone.utc).isoformat()
                updated = True
                break
        if updated:
            _write_json(DETAILS_FILE, details)
        return updated


def delete_detail(detail_id, owner_id):
    with _lock:
        details = _read_json(DETAILS_FILE)
        new_details = [
            d for d in details if not (d.get("id") == detail_id and d.get("owner_id") == owner_id)
        ]
        deleted = len(new_details) != len(details)
        if deleted:
            _write_json(DETAILS_FILE, new_details)
        return deleted
