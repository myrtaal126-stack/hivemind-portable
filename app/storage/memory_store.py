import sqlite3
import threading
from datetime import datetime, timezone
from typing import Any

from app.core.paths import DATABASE_PATH, ensure_portable_dirs


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MemoryStore:
    def __init__(self, database_path=DATABASE_PATH) -> None:
        ensure_portable_dirs()
        self.database_path = database_path
        self._lock = threading.Lock()
        self.initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self._lock, self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS chats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    input TEXT NOT NULL,
                    plan TEXT NOT NULL,
                    worker TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def add_chat(self, role: str, content: str) -> int:
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO chats (role, content, created_at) VALUES (?, ?, ?)",
                (role, content, utc_now()),
            )
            return int(cursor.lastrowid)

    def add_memory(self, kind: str, content: str, source: str) -> int:
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO memories (kind, content, source, created_at) VALUES (?, ?, ?, ?)",
                (kind, content, source, utc_now()),
            )
            return int(cursor.lastrowid)

    def add_task(self, title: str, input_text: str, plan: str, worker: str, status: str, result: str) -> int:
        with self._lock, self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (title, input, plan, worker, status, result, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (title, input_text, plan, worker, status, result, utc_now()),
            )
            return int(cursor.lastrowid)

    def list_chats(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._fetch_all("SELECT * FROM chats ORDER BY id DESC LIMIT ?", (limit,))

    def list_tasks(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._fetch_all("SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (limit,))

    def list_memories(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._fetch_all("SELECT * FROM memories ORDER BY id DESC LIMIT ?", (limit,))

    def _fetch_all(self, query: str, params: tuple[Any, ...]) -> list[dict[str, Any]]:
        with self._lock, self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [dict(row) for row in rows]
