"""Optional local-only semantic embeddings and cosine retrieval.

The sentence-transformers adapter loads a model from a user-provided local directory.
It explicitly disables remote model downloads. The core vector store has no heavy
third-party dependency and is testable with a small fake embedding provider.
"""

from __future__ import annotations

import math
import sqlite3
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class EmbeddingProvider(Protocol):
    def encode(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        """Return one dense vector for each input string."""


class LocalSentenceTransformer:
    """Lazy SentenceTransformer adapter that refuses network model downloads."""

    def __init__(
        self,
        model_directory: Path,
        *,
        device: str = "cpu",
        batch_size: int = 4,
    ) -> None:
        if not model_directory.expanduser().is_dir():
            raise FileNotFoundError(f"Local embedding model directory not found: {model_directory}")
        if device not in {"cpu", "cuda"}:
            raise ValueError("device must be 'cpu' or 'cuda'")
        if batch_size < 1 or batch_size > 64:
            raise ValueError("batch_size must be between 1 and 64")
        self.model_directory = model_directory.expanduser().resolve()
        self.device = device
        self.batch_size = batch_size
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "Local semantic search requires: pip install -e ".[semantic]""
                ) from exc
            self._model = SentenceTransformer(
                str(self.model_directory),
                device=self.device,
                local_files_only=True,
            )
        return self._model

    def encode(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        if not texts:
            return []
        model = self._load()
        vectors = model.encode(
            list(texts),
            batch_size=self.batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [vector.tolist() for vector in vectors]


@dataclass(frozen=True, slots=True)
class SemanticResult:
    path: str
    chunk: str
    score: float


def split_text(text: str, *, max_chars: int = 1200) -> list[str]:
    """Split text into bounded paragraph-aware chunks for embedding."""
    if max_chars < 100:
        raise ValueError("max_chars must be at least 100")
    paragraphs = [part.strip() for part in text.splitlines() if part.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        while len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(paragraph[:max_chars])
            paragraph = paragraph[max_chars:]
        candidate = f"{current}\n{paragraph}" if current else paragraph
        if len(candidate) > max_chars:
            if current:
                chunks.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


class EmbeddingStore:
    """SQLite persistence for normalized float32 vectors."""

    def __init__(self, database: Path) -> None:
        self.database = database
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS embeddings (
                    path TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    chunk_text TEXT NOT NULL,
                    dimension INTEGER NOT NULL,
                    vector BLOB NOT NULL,
                    PRIMARY KEY(path, chunk_index)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_embeddings_path ON embeddings(path)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database, timeout=30)

    @staticmethod
    def _normalize(vector: Sequence[float]) -> tuple[float, ...]:
        values = tuple(float(value) for value in vector)
        if not values or not all(math.isfinite(value) for value in values):
            raise ValueError("Embedding vectors must contain finite numeric values")
        norm = math.sqrt(sum(value * value for value in values))
        if norm == 0:
            raise ValueError("Embedding vector cannot be zero")
        return tuple(value / norm for value in values)

    def upsert_document(
        self,
        path: str,
        chunks: Sequence[str],
        vectors: Sequence[Sequence[float]],
    ) -> None:
        if len(chunks) != len(vectors):
            raise ValueError("Each text chunk must have exactly one embedding")
        rows = []
        expected_dimension: int | None = None
        for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True)):
            normalized = self._normalize(vector)
            if expected_dimension is None:
                expected_dimension = len(normalized)
            if len(normalized) != expected_dimension:
                raise ValueError("All embeddings in a document must have the same dimension")
            rows.append(
                (
                    path,
                    index,
                    chunk,
                    len(normalized),
                    struct.pack(f"<{len(normalized)}f", *normalized),
                )
            )
        with self._connect() as connection:
            connection.execute("DELETE FROM embeddings WHERE path = ?", (path,))
            connection.executemany(
                """
                INSERT INTO embeddings(path, chunk_index, chunk_text, dimension, vector)
                VALUES (?, ?, ?, ?, ?)
                """,
                rows,
            )

    def remove(self, path: str) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM embeddings WHERE path = ?", (path,))

    def search(
        self, query_vector: Sequence[float], *, limit: int = 20
    ) -> list[SemanticResult]:
        if not 1 <= limit <= 200:
            raise ValueError("limit must be between 1 and 200")
        query = self._normalize(query_vector)
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT path, chunk_text, dimension, vector FROM embeddings"
            ).fetchall()
        best: dict[str, SemanticResult] = {}
        for path, chunk, dimension, blob in rows:
            if int(dimension) != len(query):
                continue
            vector = struct.unpack(f"<{dimension}f", blob)
            score = sum(left * right for left, right in zip(query, vector, strict=True))
            result = SemanticResult(str(path), str(chunk), float(score))
            if path not in best or score > best[path].score:
                best[str(path)] = result
        return sorted(best.values(), key=lambda result: result.score, reverse=True)[:limit]


class SemanticSearch:
    """Chunk, embed, persist, and retrieve local document vectors."""

    def __init__(
        self,
        database: Path,
        provider: EmbeddingProvider,
        *,
        chunk_size: int = 1200,
    ) -> None:
        self.provider = provider
        self.store = EmbeddingStore(database)
        self.chunk_size = chunk_size

    def index(self, path: str, text: str) -> int:
        chunks = split_text(text, max_chars=self.chunk_size)
        if not chunks:
            self.store.remove(path)
            return 0
        vectors = self.provider.encode(chunks)
        self.store.upsert_document(path, chunks, vectors)
        return len(chunks)

    def search(self, query: str, *, limit: int = 20) -> list[SemanticResult]:
        if not query.strip():
            return []
        vectors = self.provider.encode([query])
        if len(vectors) != 1:
            raise RuntimeError("Embedding provider returned an invalid query result")
        return self.store.search(vectors[0], limit=limit)
