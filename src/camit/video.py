"""Optional local video-frame indexing with OpenCV and a local CLIP model."""

from __future__ import annotations

from pathlib import Path

from camit.embeddings import EmbeddingStore, SemanticResult


class LocalVideoFrameSearch:
    """Sample video frames and index them into the shared local CLIP vector store."""

    def __init__(self, database: Path, model_directory: Path, *, device: str = "cpu"):
        from camit.image_search import LocalCLIPSearch

        self.clip = LocalCLIPSearch(database, model_directory, device=device)
        self.store: EmbeddingStore = self.clip.store

    def index_video(self, path: Path, *, interval_seconds: float = 10.0) -> int:
        if interval_seconds < 0.5 or interval_seconds > 3600:
            raise ValueError("interval_seconds must be between 0.5 and 3600")
        if not path.is_file():
            raise FileNotFoundError(path)
        try:
            import cv2
            from PIL import Image
        except ImportError as exc:
            raise RuntimeError(
                'Video frame indexing requires: pip install -e ".[video]"'
            ) from exc

        capture = cv2.VideoCapture(str(path))
        if not capture.isOpened():
            capture.release()
            raise ValueError(f"Could not open video: {path}")
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            capture.release()
            raise ValueError("Video has invalid frame-rate or frame-count metadata")
        duration = frame_count / fps
        timestamps = []
        current = 0.0
        while current < duration:
            timestamps.append(current)
            current += interval_seconds

        frames = []
        keys = []
        chunks = []
        try:
            for timestamp in timestamps:
                capture.set(cv2.CAP_PROP_POS_MSEC, timestamp * 1000)
                ok, frame = capture.read()
                if not ok:
                    continue
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(rgb))
                keys.append(f"{path.resolve()}#t={timestamp:.2f}s")
                chunks.append(f"Video: {path.name} · frame at {timestamp:.2f} seconds")
        finally:
            capture.release()

        if not frames:
            return 0
        try:
            vectors = self.clip._load().encode(
                frames,
                batch_size=4,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
        finally:
            for frame in frames:
                frame.close()
        for key, chunk, vector in zip(keys, chunks, vectors, strict=True):
            self.store.upsert_document(key, [chunk], [vector.tolist()])
        return len(keys)

    def search(self, query: str, *, limit: int = 20) -> list[SemanticResult]:
        return self.clip.search(query, limit=limit)
