"""User collection model for student accounts."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from bson import ObjectId

from models.db import get_db


def _serialize_user(doc: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "email": doc.get("email", ""),
        "college": doc.get("college", ""),
        "branch": doc.get("branch", ""),
        "created_at": doc["created_at"].isoformat()
        if isinstance(doc.get("created_at"), datetime)
        else doc.get("created_at"),
    }


def create_user(
    name: str,
    email: str,
    password_hash: str,
    college: str = "",
    branch: str = "",
) -> dict[str, Any]:
    """Insert a new user document and return its serialized representation."""
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "name": name.strip(),
        "email": email.strip().lower(),
        "password_hash": password_hash,
        "college": college.strip(),
        "branch": branch.strip(),
        "created_at": now,
        "updated_at": now,
    }
    result = db.users.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize_user(doc)


def find_user_by_email(email: str) -> Optional[dict[str, Any]]:
    """Fetch raw user document (including password_hash) by email."""
    db = get_db()
    return db.users.find_one({"email": email.strip().lower()})


def find_user_by_id(user_id: str) -> Optional[dict[str, Any]]:
    """Fetch serialized user document by ObjectId string."""
    db = get_db()
    try:
        oid = ObjectId(user_id)
    except Exception:
        return None
    doc = db.users.find_one({"_id": oid})
    return _serialize_user(doc)


def update_user_profile(
    user_id: str, name: str, college: str = "", branch: str = ""
) -> Optional[dict[str, Any]]:
    """Update profile fields for a student account."""
    db = get_db()
    try:
        oid = ObjectId(user_id)
    except Exception:
        return None
    db.users.update_one(
        {"_id": oid},
        {
            "$set": {
                "name": name.strip(),
                "college": college.strip(),
                "branch": branch.strip(),
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    return find_user_by_id(user_id)


def serialize_user_doc(doc: dict[str, Any]) -> dict[str, Any]:
    """Public helper to serialize an internal user document safely."""
    return _serialize_user(doc)
