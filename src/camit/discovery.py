"""Read-only filesystem discovery with explicit exclusions and size limits."""

from __future__ import annotations

import os
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

DEFAULT_EXCLUDED_DIRECTORIES = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".next", ".nuxt", ".cache", ".tox", "dist", "build",
    "appdata", "windows", "program files", "program files (x86)",
    "programdata", "$recycle.bin", "system volume information",
}


@dataclass(frozen=True, slots=True)
class DiscoveredFile:
    path: Path
    size_bytes: int
    mtime_ns: int


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def discover_files(
    root: Path,
    *,
    excluded_paths: Sequence[Path] = (),
    max_file_size_bytes: int = 200 * 1024 * 1024,
) -> Iterator[DiscoveredFile]:
    """Yield eligible regular files without following directory symlinks."""
    if max_file_size_bytes < 1:
        raise ValueError("max_file_size_bytes must be positive")
    resolved_root = root.expanduser().resolve(strict=True)
    if not resolved_root.is_dir():
        raise NotADirectoryError(resolved_root)
    exclusions = tuple(path.expanduser().resolve(strict=False) for path in excluded_paths)

    for current, directories, filenames in os.walk(resolved_root, followlinks=False):
        current_path = Path(current)
        directories[:] = [
            name
            for name in directories
            if name.lower() not in DEFAULT_EXCLUDED_DIRECTORIES
            and not (current_path / name).is_symlink()
            and not any(
                _is_within((current_path / name).resolve(strict=False), excluded)
                for excluded in exclusions
            )
        ]
        for filename in filenames:
            candidate = current_path / filename
            try:
                if candidate.is_symlink():
                    continue
                resolved = candidate.resolve(strict=True)
                if any(
                    _is_within(resolved, excluded) or _is_within(excluded, resolved)
                    for excluded in exclusions
                ):
                    continue
                stat = candidate.stat(follow_symlinks=False)
                if not candidate.is_file() or stat.st_size > max_file_size_bytes:
                    continue
            except (OSError, RuntimeError):
                continue
            yield DiscoveredFile(
                path=resolved,
                size_bytes=stat.st_size,
                mtime_ns=stat.st_mtime_ns,
            )
