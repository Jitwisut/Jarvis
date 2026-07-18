from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class CommandLogStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS command_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    intent TEXT NOT NULL,
                    tool TEXT,
                    status TEXT NOT NULL,
                    detail TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def add(
        self, command: str, intent: str, tool: str | None, status: str, detail: str
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO command_logs (command, intent, tool, status, detail, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (command, intent, tool, status, detail, datetime.now(timezone.utc).isoformat()),
            )

    def recent(self, limit: int = 30) -> list[dict[str, str | int | None]]:
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT * FROM command_logs ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

