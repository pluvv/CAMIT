"""Local index maintenance, backup/restore, and result export."""

from __future__ import annotations

import csv
import json
import os
import sqlite3
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from camit.search import SearchResult


def _validate_camit_database(connection: sqlite3.Connection) -> None:
    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"
        )
    }
    required = {"files", "documents", "documents_fts"}
    if not required.issubset(tables):
        missing = ", ".join(sorted(required - tables))
        raise sqlite3.DatabaseError(
            f"Backup is corrupt or not a complete CAMIT index; missing: {missing}"
        )


def backup_database(database: Path, destination: Path) -> None:
    """Create a consistent SQLite backup, including committed WAL contents."""
    if not database.is_file():
        raise FileNotFoundError(database)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if database.resolve() == destination.resolve():
        raise ValueError("Backup destination must differ from the active database")
    with sqlite3.connect(database) as source, sqlite3.connect(destination) as target:
        _validate_camit_database(source)
        source.backup(target)
        result = target.execute("PRAGMA integrity_check").fetchone()
        if not result or result[0] != "ok":
            raise sqlite3.DatabaseError("Backup integrity check failed")


def restore_database(backup: Path, database: Path) -> None:
    """Validate a backup and atomically replace the destination database.

    The application must be closed before restore so no live connection can keep
    writing to the destination database.
    """
    if not backup.is_file():
        raise FileNotFoundError(backup)
    if backup.resolve() == database.resolve():
        raise ValueError("Backup and destination must be different files")
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(backup) as source:
        _validate_camit_database(source)
        result = source.execute("PRAGMA integrity_check").fetchone()
        if not result or result[0] != "ok":
            raise sqlite3.DatabaseError("Backup is corrupt; restore was cancelled")
        with tempfile.NamedTemporaryFile(
            prefix=f".{database.name}.", suffix=".restore", dir=database.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        try:
            target = sqlite3.connect(temporary_path)
            try:
                source.backup(target)
                _validate_camit_database(target)
                result = target.execute("PRAGMA integrity_check").fetchone()
                if not result or result[0] != "ok":
                    raise sqlite3.DatabaseError("Restored database failed integrity check")
            finally:
                target.close()
            os.replace(temporary_path, database)
        finally:
            temporary_path.unlink(missing_ok=True)


def export_search_results(
    results: Sequence[SearchResult],
    destination: Path,
    *,
    format: str | None = None,
) -> None:
    """Export search results to CSV or JSON based on explicit format or suffix."""
    selected_format = (format or destination.suffix.lstrip(".")).lower()
    if selected_format not in {"csv", "json"}:
        raise ValueError("Export format must be csv or json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "path": result.path,
            "title": result.title,
            "snippet": result.snippet,
            "score": result.score,
        }
        for result in results
    ]
    if selected_format == "json":
        destination.write_text(
            json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return
    with destination.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["path", "title", "snippet", "score"]
        )
        writer.writeheader()
        writer.writerows(rows)


@dataclass(frozen=True, slots=True)
class DuplicateContentGroup:
    """Files with identical extracted text content."""

    content_sha256: str
    paths: tuple[str, ...]


def find_duplicate_content(database: Path) -> list[DuplicateContentGroup]:
    """Find exact duplicate extracted text; this is not perceptual similarity."""
    if not database.is_file():
        return []
    with sqlite3.connect(database) as connection:
        rows = connection.execute(
            """
            SELECT content_sha256, GROUP_CONCAT(path, char(10)) AS paths
            FROM files
            WHERE content_sha256 IS NOT NULL AND status = 'indexed'
            GROUP BY content_sha256
            HAVING COUNT(*) > 1
            ORDER BY COUNT(*) DESC
            """
        ).fetchall()
    return [
        DuplicateContentGroup(
            content_sha256=str(digest),
            paths=tuple(str(paths).split("\n")),
        )
        for digest, paths in rows
    ]
