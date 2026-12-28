"""SQLite FTS5 search over locally extracted file content."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SearchResult:
    path: str
    title: str
    snippet: str
    score: float


class SearchIndex:
    """Full-text index stored alongside CAMIT's metadata database."""

    def __init__(self, database: Path) -> None:
        self.database = database
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    path TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            try:
                connection.execute(
                    """
                    CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts
                    USING fts5(path UNINDEXED, title, content,
                               tokenize='unicode61 remove_diacritics 2')
                    """
                )
            except sqlite3.OperationalError as exc:
                raise RuntimeError(
                    "This Python SQLite build does not include FTS5 support."
                ) from exc

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database, timeout=30)
        connection.row_factory = sqlite3.Row
        return connection

    def upsert(self, path: str, title: str, content: str) -> None:
        """Atomically replace one document in the content and FTS tables."""
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO documents(path, title, content, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(path) DO UPDATE SET
                    title = excluded.title,
                    content = excluded.content,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (path, title, content),
            )
            connection.execute("DELETE FROM documents_fts WHERE path = ?", (path,))
            connection.execute(
                "INSERT INTO documents_fts(path, title, content) VALUES (?, ?, ?)",
                (path, title, content),
            )

    def remove(self, path: str) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM documents_fts WHERE path = ?", (path,))
            connection.execute("DELETE FROM documents WHERE path = ?", (path,))

    def search(
        self,
        query: str,
        *,
        limit: int = 50,
        extension: str | None = None,
        path_contains: str | None = None,
    ) -> list[SearchResult]:
        """Search all query terms; user input is tokenized, never treated as SQL."""
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        tokens = re.findall(r"[\w-]+", query, flags=re.UNICODE)
        if not tokens:
            return []
        # Quoting each token prevents user-provided FTS operators from changing the query.
        match_query = " AND ".join('"' + token.replace('"', '""') + '"' for token in tokens)
        clauses = ["documents_fts MATCH ?"]
        parameters: list[object] = [match_query]
        if extension:
            normalized_extension = extension.lower()
            if not normalized_extension.startswith("."):
                normalized_extension = f".{normalized_extension}"
            if not re.fullmatch(r"\.[a-z0-9]{1,12}", normalized_extension):
                raise ValueError("extension must be a simple file extension")
            clauses.append("lower(path) LIKE ?")
            parameters.append(f"%{normalized_extension}")
        if path_contains:
            escaped = path_contains.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            clauses.append("lower(path) LIKE lower(?) ESCAPE '\\\\'")
            parameters.append(f"%{escaped}%")
        parameters.append(limit)
        with self._connect() as connection:
            rows = connection.execute(
                f"""
                SELECT path, title,
                       snippet(documents_fts, 2, '[', ']', ' … ', 18) AS excerpt,
                       bm25(documents_fts) AS rank
                FROM documents_fts
                WHERE {" AND ".join(clauses)}
                ORDER BY rank
                LIMIT ?
                """,
                parameters,
            ).fetchall()
        return [
            SearchResult(
                path=str(row["path"]),
                title=str(row["title"]),
                snippet=str(row["excerpt"]),
                score=float(row["rank"]),
            )
            for row in rows
        ]

    def count(self) -> int:
        with self._connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS n FROM documents").fetchone()
        return int(row["n"])
