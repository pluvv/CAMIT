"""SQLite-backed file catalogue and indexing state."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class FileEntry:
    path: str
    size_bytes: int
    mtime_ns: int
    status: str


class Catalogue:
    """Owns CAMIT's metadata database; original files are never modified."""

    def __init__(self, database: Path) -> None:
        self.database = database
        self.database.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY,
                    path TEXT NOT NULL UNIQUE,
                    size_bytes INTEGER NOT NULL CHECK (size_bytes >= 0),
                    mtime_ns INTEGER NOT NULL,
                    content_sha256 TEXT,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'indexed', 'error', 'unsupported')),
                    error TEXT,
                    indexed_at TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_files_status ON files(status)"
            )

    def upsert_discovered(self, path: str, size_bytes: int, mtime_ns: int) -> str:
        """Insert a file or mark changed metadata as pending; return its status."""
        with self._connect() as connection:
            row = connection.execute(
                "SELECT size_bytes, mtime_ns, status FROM files WHERE path = ?",
                (path,),
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT INTO files(path, size_bytes, mtime_ns) VALUES (?, ?, ?)",
                    (path, size_bytes, mtime_ns),
                )
                return "pending"
            if row["size_bytes"] != size_bytes or row["mtime_ns"] != mtime_ns:
                connection.execute(
                    """
                    UPDATE files
                    SET size_bytes = ?, mtime_ns = ?, status = 'pending',
                        content_sha256 = NULL, error = NULL, indexed_at = NULL,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE path = ?
                    """,
                    (size_bytes, mtime_ns, path),
                )
                return "pending"
            return str(row["status"])

    def mark_indexed(self, path: str, content_sha256: str | None = None) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE files
                SET status = 'indexed', content_sha256 = ?, error = NULL,
                    indexed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                WHERE path = ?
                """,
                (content_sha256, path),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"File is not in the catalogue: {path}")

    def mark_error(self, path: str, message: str) -> None:
        safe_message = message[:1000]
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE files
                SET status = 'error', error = ?, updated_at = CURRENT_TIMESTAMP
                WHERE path = ?
                """,
                (safe_message, path),
            )
            if cursor.rowcount == 0:
                raise KeyError(f"File is not in the catalogue: {path}")

    def get(self, path: str) -> FileEntry | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT path, size_bytes, mtime_ns, status FROM files WHERE path = ?",
                (path,),
            ).fetchone()
        if row is None:
            return None
        return FileEntry(
            path=str(row["path"]),
            size_bytes=int(row["size_bytes"]),
            mtime_ns=int(row["mtime_ns"]),
            status=str(row["status"]),
        )

    def counts(self) -> dict[str, int]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS count FROM files GROUP BY status"
            ).fetchall()
        return {str(row["status"]): int(row["count"]) for row in rows}
