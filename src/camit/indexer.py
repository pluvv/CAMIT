"""Orchestration for incremental local text indexing."""

from __future__ import annotations

import hashlib
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from camit.catalogue import Catalogue
from camit.discovery import discover_files
from camit.embeddings import SemanticSearch
from camit.extractors import extract_text
from camit.search import SearchIndex

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class IndexReport:
    discovered: int
    indexed: int
    skipped: int
    errors: int


class TextIndexer:
    """Indexes supported text files without modifying source files."""

    def __init__(
        self,
        database: Path,
        *,
        max_file_size_bytes: int = 200 * 1024 * 1024,
        semantic_search: SemanticSearch | None = None,
    ):
        self.catalogue = Catalogue(database)
        self.search = SearchIndex(database)
        self.semantic_search = semantic_search
        self.max_file_size_bytes = max_file_size_bytes

    def index_roots(
        self,
        roots: Sequence[Path],
        *,
        excluded_paths: Sequence[Path] = (),
        force: bool = False,
    ) -> IndexReport:
        discovered = indexed = skipped = errors = 0
        for root in roots:
            for item in discover_files(
                root,
                excluded_paths=excluded_paths,
                max_file_size_bytes=self.max_file_size_bytes,
            ):
                discovered += 1
                path = str(item.path)
                status = self.catalogue.upsert_discovered(
                    path, item.size_bytes, item.mtime_ns
                )
                if status == "indexed" and not force:
                    skipped += 1
                    continue
                try:
                    text = extract_text(item.path)
                    if not text.strip():
                        self.catalogue.mark_indexed(path, hashlib.sha256(b"").hexdigest())
                        self.search.remove(path)
                        if self.semantic_search is not None:
                            self.semantic_search.store.remove(path)
                        skipped += 1
                        continue
                    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
                    self.search.upsert(path, item.path.name, text)
                    self.catalogue.mark_indexed(path, digest)
                    if self.semantic_search is not None:
                        try:
                            self.semantic_search.index(path, text)
                        except Exception:
                            logger.exception("Semantic indexing failed for %s", path)
                            self.semantic_search.store.remove(path)
                            errors += 1
                    indexed += 1
                except ValueError as exc:
                    self.search.remove(path)
                    if self.semantic_search is not None:
                        self.semantic_search.store.remove(path)
                    self.catalogue.mark_error(path, str(exc))
                    skipped += 1
                except Exception as exc:
                    logger.exception("Failed to index %s", path)
                    self.search.remove(path)
                    if self.semantic_search is not None:
                        self.semantic_search.store.remove(path)
                    self.catalogue.mark_error(path, str(exc))
                    errors += 1
        return IndexReport(discovered, indexed, skipped, errors)
