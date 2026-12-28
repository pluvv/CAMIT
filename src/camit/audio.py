"""Optional offline audio transcription with a pre-downloaded Whisper model."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class TranscriptSegment:
    start_seconds: float
    end_seconds: float
    text: str


class LocalAudioTranscriber:
    """Transcribe audio using a local faster-whisper model directory only."""

    def __init__(
        self,
        model_directory: Path,
        *,
        device: str = "cpu",
        compute_type: str | None = None,
        language: str | None = None,
        beam_size: int = 3,
    ) -> None:
        model_path = model_directory.expanduser().resolve()
        if not model_path.is_dir():
            raise FileNotFoundError(f"Local Whisper model directory not found: {model_path}")
        if device not in {"cpu", "cuda"}:
            raise ValueError("device must be 'cpu' or 'cuda'")
        if beam_size < 1 or beam_size > 10:
            raise ValueError("beam_size must be between 1 and 10")
        self.model_directory = model_path
        self.device = device
        self.compute_type = compute_type or ("int8" if device == "cpu" else "float16")
        self.language = language
        self.beam_size = beam_size
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise RuntimeError(
                    'Offline audio transcription requires: pip install -e ".[audio]"'
                ) from exc
            self._model = WhisperModel(
                str(self.model_directory),
                device=self.device,
                compute_type=self.compute_type,
                local_files_only=True,
            )
        return self._model

    def transcribe(self, audio_path: Path) -> Iterator[TranscriptSegment]:
        """Yield timestamped transcript segments from a local audio file."""
        if not audio_path.is_file():
            raise FileNotFoundError(audio_path)
        segments, _info = self._load().transcribe(
            str(audio_path),
            language=self.language,
            beam_size=self.beam_size,
            vad_filter=True,
        )
        for segment in segments:
            text = str(segment.text).strip()
            if text:
                yield TranscriptSegment(
                    start_seconds=float(segment.start),
                    end_seconds=float(segment.end),
                    text=text,
                )

    def transcribe_text(self, audio_path: Path) -> str:
        """Return a plain transcript with timestamps suitable for FTS indexing."""
        return "\n".join(
            f"[{segment.start_seconds:.2f}-{segment.end_seconds:.2f}] {segment.text}"
            for segment in self.transcribe(audio_path)
        )
