"""SQLite 连接与建表。"""

import logging
import os
import sqlite3

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = "app.db"

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
)
"""

_connection: sqlite3.Connection | None = None


def get_connection() -> sqlite3.Connection:
    global _connection
    if _connection is None:
        path = os.environ.get("DATABASE_PATH", DEFAULT_DB_PATH)
        _connection = sqlite3.connect(path, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        logger.info("已连接 SQLite 数据库: %s", path)
    return _connection


def init_db() -> None:
    conn = get_connection()
    conn.execute(CREATE_USERS_TABLE)
    conn.commit()
    logger.info("users 表已就绪")
