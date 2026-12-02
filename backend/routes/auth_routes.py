"""Authentication and student profile routes."""

from __future__ import annotations

from flask import Blueprint, g, jsonify, request
from pymongo.errors import DuplicateKeyError

from models.user_model import (
    create_user,
    find_user_by_email,
    serialize_user_doc,
    update_user_profile,
)
from utils.authentication import (
    create_access_token,
    hash_password,
    token_required,
    verify_password,
)
from utils.validators import validate_login, validate_registration

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    """Register a new student account and issue a JWT token."""
    data = request.get_json(silent=True) or {}
    valid, error = validate_registration(data)
    if not valid:
        return jsonify({"error": error}), 400

    email = data["email"].strip().lower()
    if find_user_by_email(email):
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = hash_password(data["password"])
    try:
        user = create_user(
            name=data["name"],
            email=email,
            password_hash=pw_hash,
            college=data.get("college") or "",
            branch=data.get("branch") or "",
        )
    except DuplicateKeyError:
        return jsonify({"error": "An account with this email already exists."}), 409

    token = create_access_token(user["id"], user["email"])
    return jsonify({"token": token, "user": user}), 201


@auth_bp.post("/login")
def login():
    """Authenticate an existing student and return a JWT token."""
    data = request.get_json(silent=True) or {}
    valid, error = validate_login(data)
    if not valid:
        return jsonify({"error": error}), 400

    user_doc = find_user_by_email(data["email"])
    if not user_doc or not verify_password(data["password"], user_doc.get("password_hash", "")):
        return jsonify({"error": "Invalid email address or password."}), 401

    user = serialize_user_doc(user_doc)
    token = create_access_token(user["id"], user["email"])
    return jsonify({"token": token, "user": user}), 200


@auth_bp.get("/me")
@token_required
def get_me():
    """Return the currently authenticated student's profile."""
    return jsonify({"user": g.current_user}), 200


@auth_bp.put("/profile")
@token_required
def update_profile():
    """Update authenticated student's profile details."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if len(name) < 2 or len(name) > 80:
        return jsonify({"error": "Full name must be between 2 and 80 characters."}), 400

    updated = update_user_profile(
        g.current_user["id"],
        name=name,
        college=data.get("college") or "",
        branch=data.get("branch") or "",
    )
    return jsonify({"user": updated}), 200
