"""Optional local CLIP image/text retrieval.

A compatible CLIP SentenceTransformer model must already exist on disk. Model loading
is local-only; CAMIT never downloads weights in this adapter.
"""

from __future__ import annotations

from pathlib import Path

from camit.embeddings import EmbeddingStore, SemanticResult


class LocalCLIPSearch:
    """Index local images and retrieve them using natural-language descriptions."""

    def __init__(self, database: Path, model_directory: Path, *, device: str = "cpu"):
        model_path = model_directory.expanduser().resolve()
        if not model_path.is_dir():
            raise FileNotFoundError(f"Local CLIP model directory not found: {model_path}")
        if device not in {"cpu", "cuda"}:
            raise ValueError("device must be 'cpu' or 'cuda'")
        self.database = database
        self.model_directory = model_path
        self.device = device
        self.store = EmbeddingStore(database)
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    'Local image search requires: pip install -e ".[semantic,media]"'
                ) from exc
            self._model = SentenceTransformer(
                str(self.model_directory),
                device=self.device,
                local_files_only=True,
            )
        return self._model

    def index_image(self, path: Path) -> None:
        try:
            from PIL import Image
        except ImportError as exc:
            raise RuntimeError('Image search requires: pip install -e ".[media]"') from exc
        with Image.open(path) as image:
            rgb = image.convert("RGB")
            try:
                vector = self._load().encode(
                    [rgb],
                    convert_to_numpy=True,
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )[0]
            finally:
                rgb.close()
        self.store.upsert_document(
            str(path.resolve()),
            [f"Image: {path.name}"],
            [vector.tolist() if hasattr(vector, "tolist") else list(vector)],
        )

    def search(self, query: str, *, limit: int = 20) -> list[SemanticResult]:
        if not query.strip():
            return []
        vectors = self._load().encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        if len(vectors) != 1:
            raise RuntimeError("CLIP model returned an invalid query embedding")
        return self.store.search(vectors[0].tolist(), limit=limit)
