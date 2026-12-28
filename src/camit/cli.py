"""Command-line interface for CAMIT's local indexing engine."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from camit.catalogue import Catalogue
from camit.indexer import TextIndexer
from camit.maintenance import backup_database, find_duplicate_content, restore_database
from camit.paths import AppPaths
from camit.search import SearchIndex


def _database_path(value: str | None) -> Path:
    return Path(value).expanduser() if value else AppPaths.default().database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="camit-cli",
        description="Local-first file indexing and search.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    index = subparsers.add_parser("index", help="Index text files in one or more folders")
    index.add_argument("folders", nargs="+", type=Path)
    index.add_argument("--database")
    index.add_argument("--exclude", action="append", default=[], type=Path)
    index.add_argument("--max-file-size-mb", type=int, default=200)
    index.add_argument("--force", action="store_true", help="Re-extract unchanged files")

    search = subparsers.add_parser("search", help="Search indexed text")
    search.add_argument("query")
    search.add_argument("--database")
    search.add_argument("--limit", type=int, default=20)
    search.add_argument("--extension", help="Restrict results to a file extension")
    search.add_argument("--path-contains", help="Restrict results to paths containing text")

    status = subparsers.add_parser("status", help="Show catalogue and search-index counts")
    status.add_argument("--database")

    backup = subparsers.add_parser("backup", help="Create a validated SQLite backup")
    backup.add_argument("destination", type=Path)
    backup.add_argument("--database")

    restore = subparsers.add_parser("restore", help="Restore a validated SQLite backup")
    restore.add_argument("source", type=Path)
    restore.add_argument("--database")

    duplicates = subparsers.add_parser(
        "duplicates", help="Find files with identical extracted text"
    )
    duplicates.add_argument("--database")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    database = _database_path(getattr(args, "database", None))

    if args.command == "index":
        if args.max_file_size_mb < 1:
            print("--max-file-size-mb must be positive", file=sys.stderr)
            return 2
        Catalogue(database)
        SearchIndex(database)
        report = TextIndexer(
            database, max_file_size_bytes=args.max_file_size_mb * 1024 * 1024
        ).index_roots(
            args.folders,
            excluded_paths=args.exclude,
            force=args.force,
        )
        print(
            f"Discovered: {report.discovered} | Indexed: {report.indexed} | "
            f"Skipped: {report.skipped} | Errors: {report.errors}"
        )
        return 1 if report.errors else 0

    if args.command == "search":
        matches = SearchIndex(database).search(
            args.query,
            limit=args.limit,
            extension=args.extension,
            path_contains=args.path_contains,
        )
        for result in matches:
            print(f"{result.title}\n{result.path}\n{result.snippet}\n")
        print(f"{len(matches)} result(s)")
        return 0

    if args.command == "status":
        catalogue = Catalogue(database)
        counts = catalogue.counts()
        print(f"Database: {database}")
        print(f"Files: {sum(counts.values())}")
        for state, count in sorted(counts.items()):
            print(f"  {state}: {count}")
        print(f"Searchable documents: {SearchIndex(database).count()}")
        return 0

    if args.command == "backup":
        backup_database(database, args.destination)
        print(f"Backup created: {args.destination}")
        return 0

    if args.command == "restore":
        restore_database(args.source, database)
        print(f"Index restored: {database}")
        return 0

    if args.command == "duplicates":
        groups = find_duplicate_content(database)
        for group in groups:
            print(f"{len(group.paths)} files · {group.content_sha256}")
            for path in group.paths:
                print(f"  {path}")
        print(f"{len(groups)} duplicate group(s)")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
