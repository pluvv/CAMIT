"""Dependency-free polling watcher for local folder changes."""

from __future__ import annotations

import logging
import os
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path

logger = logging.getLogger(__name__)


class PollingFileWatcher:
    """Detect new and modified files without installing a filesystem driver.

    Deletions are intentionally not inferred: inaccessible folders and transient
    filesystem errors must never cause CAMIT to erase indexed content.
    """

    def __init__(
        self,
        roots: Sequence[Path],
        on_change: Callable[[Path], None],
        *,
        interval_seconds: float = 3.0,
        max_file_size_bytes: int = 200 * 1024 * 1024,
    ) -> None:
        if interval_seconds < 0.25:
            raise ValueError("interval_seconds must be at least 0.25")
        if max_file_size_bytes < 1:
            raise ValueError("max_file_size_bytes must be positive")
        self.roots = tuple(root.expanduser().resolve() for root in roots)
        self.on_change = on_change
        self.interval_seconds = interval_seconds
        self.max_file_size_bytes = max_file_size_bytes
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._snapshot: dict[Path, tuple[int, int]] = {}

    def _scan(self) -> dict[Path, tuple[int, int]]:
        current: dict[Path, tuple[int, int]] = {}
        for root in self.roots:
            if not root.is_dir():
                continue
            for directory, names, filenames in os.walk(
                root, followlinks=False
            ):
                base = Path(directory)
                names[:] = [
                    name for name in names
                    if name.lower() not in {
                        ".git", ".venv", "venv", "node_modules", "__pycache__",
                        "windows", "program files", "programdata",
                    }
                    and not (base / name).is_symlink()
                ]
                for filename in filenames:
                    path = base / filename
                    try:
                        if path.is_symlink() or not path.is_file():
                            continue
                        stat = path.stat(follow_symlinks=False)
                        if stat.st_size <= self.max_file_size_bytes:
                            current[path.resolve()] = (stat.st_size, stat.st_mtime_ns)
                    except OSError:
                        logger.debug("Could not inspect watched path %s", path, exc_info=True)
        return current

    def scan_once(self) -> list[Path]:
        """Perform one scan and invoke callbacks for new or modified files."""
        current = self._scan()
        changed = [
            path for path, metadata in current.items()
            if self._snapshot.get(path) != metadata
        ]
        self._snapshot = current
        for path in changed:
            try:
                self.on_change(path)
            except Exception:
                logger.exception("File watcher callback failed for %s", path)
        return changed

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        # Establish a baseline after the CLI's initial index; don't replay every
        # existing file as a "change" when the watcher starts.
        self._snapshot = self._scan()

        def run() -> None:
            while not self._stop.wait(self.interval_seconds):
                self.scan_once()

        self._thread = threading.Thread(target=run, name="CAMIT-file-watcher", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 5.0) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout)
            if self._thread.is_alive():
                raise TimeoutError("CAMIT file watcher did not stop within the timeout")
        self._thread = None
