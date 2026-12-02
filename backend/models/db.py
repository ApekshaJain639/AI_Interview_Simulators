"""MongoDB Atlas / PyMongo connection manager with index initialization."""

from __future__ import annotations

import logging
from typing import Any

import mongomock
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.errors import PyMongoError

from config import Config

logger = logging.getLogger(__name__)

_client: Any = None
_db: Any = None
_using_mock: bool = False


def get_db(force_mock: bool = False):
    """Return the active MongoDB database instance, initializing indexes once."""
    global _client, _db, _using_mock
    if _db is not None and not force_mock:
        return _db

    if force_mock:
        _client = mongomock.MongoClient()
        _db = _client[Config.MONGO_DB_NAME]
        _using_mock = True
        _ensure_indexes(_db)
        return _db

    try:
        client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=4000)
        client.admin.command("ping")
        _client = client
        _db = client[Config.MONGO_DB_NAME]
        _using_mock = False
        _ensure_indexes(_db)
        logger.info("Connected to MongoDB database: %s", Config.MONGO_DB_NAME)
        return _db
    except PyMongoError as exc:
        if Config.USE_MONGOMOCK_FALLBACK:
            logger.warning(
                "MongoDB unreachable (%s). Falling back to in-memory mongomock for local development.",
                exc,
            )
            _client = mongomock.MongoClient()
            _db = _client[Config.MONGO_DB_NAME]
            _using_mock = True
            _ensure_indexes(_db)
            return _db
        raise RuntimeError(f"Failed to connect to MongoDB: {exc}") from exc


def reset_db_for_tests():
    """Reset database singleton to a clean mongomock instance for pytest."""
    global _client, _db, _using_mock
    _client = mongomock.MongoClient()
    _db = _client[f"{Config.MONGO_DB_NAME}_test"]
    _using_mock = True
    _ensure_indexes(_db)
    return _db


def is_using_mock() -> bool:
    """Indicate whether the database is running on mongomock fallback."""
    return _using_mock


def _ensure_indexes(db) -> None:
    """Create indexes across all five MongoDB collections."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.interviews.create_index([("user_id", ASCENDING), ("started_at", DESCENDING)])
    db.interviews.create_index([("status", ASCENDING)])
    db.questions_and_answers.create_index(
        [("interview_id", ASCENDING), ("question_number", ASCENDING)]
    )
    db.evaluations.create_index(
        [("interview_id", ASCENDING), ("response_id", ASCENDING)]
    )
    db.reports.create_index([("interview_id", ASCENDING)], unique=True)
    db.reports.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
