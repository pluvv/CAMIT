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

    watch = subparsers.add_parser("watch", help="Watch folders and incrementally re-index changes")
    watch.add_argument("folders", nargs="+", type=Path)
    watch.add_argument("--database")
    watch.add_argument("--interval", type=float, default=10.0)
    watch.add_argument("--exclude", action="append", default=[], type=Path)

    transcribe = subparsers.add_parser(
        "transcribe", help="Transcribe one local audio file with a local Whisper model"
    )
    transcribe.add_argument("audio", type=Path)
    transcribe.add_argument("--model", required=True, type=Path)
    transcribe.add_argument("--database")
    transcribe.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    transcribe.add_argument("--language")

    image = subparsers.add_parser("index-image", help="Index one image with a local CLIP model")
    image.add_argument("image", type=Path)
    image.add_argument("--model", required=True, type=Path)
    image.add_argument("--database")
    image.add_argument("--device", choices=["cpu", "cuda"], default="cpu")

    video = subparsers.add_parser(
        "index-video", help="Sample and index video frames with local CLIP"
    )
    video.add_argument("video", type=Path)
    video.add_argument("--model", required=True, type=Path)
    video.add_argument("--database")
    video.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    video.add_argument("--interval", type=float, default=10.0)

    media_search = subparsers.add_parser(
        "search-media", help="Search indexed images and video frames with local CLIP"
    )
    media_search.add_argument("query")
    media_search.add_argument("--model", required=True, type=Path)
    media_search.add_argument("--database")
    media_search.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    media_search.add_argument("--limit", type=int, default=20)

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

    if args.command == "index-image":
        from camit.image_search import LocalCLIPSearch

        search = LocalCLIPSearch(database, args.model, device=args.device)
        search.index_image(args.image)
        print(f"Image indexed: {args.image.resolve()}")
        return 0

    if args.command == "index-video":
        from camit.video import LocalVideoFrameSearch

        search = LocalVideoFrameSearch(database, args.model, device=args.device)
        count = search.index_video(args.video, interval_seconds=args.interval)
        print(f"Indexed {count} video frame(s): {args.video.resolve()}")
        return 0

    if args.command == "search-media":
        from camit.image_search import LocalCLIPSearch

        results = LocalCLIPSearch(database, args.model, device=args.device).search(
            args.query, limit=args.limit
        )
        for result in results:
            print(f"{result.score:.4f}  {result.path}\n  {result.chunk}")
        print(f"{len(results)} result(s)")
        return 0

    if args.command == "transcribe":
        import hashlib

        from camit.audio import LocalAudioTranscriber

        transcriber = LocalAudioTranscriber(
            args.model, device=args.device, language=args.language
        )
        transcript = transcriber.transcribe_text(args.audio)
        if not transcript.strip():
            print("No speech detected.")
            return 0
        resolved = args.audio.expanduser().resolve(strict=True)
        stat = resolved.stat()
        Catalogue(database).upsert_discovered(str(resolved), stat.st_size, stat.st_mtime_ns)
        SearchIndex(database).upsert(str(resolved), resolved.name, transcript)
        Catalogue(database).mark_indexed(
            str(resolved), hashlib.sha256(transcript.encode("utf-8")).hexdigest()
        )
        print(f"Transcript indexed: {resolved}")
        return 0

    if args.command == "watch":
        if args.interval < 1:
            print("--interval must be at least 1 second", file=sys.stderr)
            return 2
        from camit.watcher import PollingFileWatcher

        indexer = TextIndexer(database)
        for folder in args.folders:
            report = indexer.index_roots([folder], excluded_paths=args.exclude)
            print(
                f"Initial scan {folder}: {report.indexed} indexed, "
                f"{report.skipped} skipped, {report.errors} errors"
            )

        def reindex_changed(path: Path) -> None:
            for folder in args.folders:
                try:
                    path.relative_to(folder.resolve())
                except ValueError:
                    continue
                report = indexer.index_roots([folder], excluded_paths=args.exclude)
                print(f"Change detected: {path} · {report.indexed} updated")
                break

        watcher = PollingFileWatcher(
            args.folders, reindex_changed, interval_seconds=args.interval
        )
        watcher.start()
        print("Watching folders. Press Ctrl+C to stop.")
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            watcher.stop()
            print("Watcher stopped.")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
