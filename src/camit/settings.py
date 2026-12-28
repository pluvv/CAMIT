"""Small, versioned settings store with atomic writes."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SETTINGS_VERSION = 1


@dataclass(slots=True)
class Settings:
    version: int = SETTINGS_VERSION
    indexed_roots: list[str] = field(default_factory=list)
    excluded_paths: list[str] = field(default_factory=list)
    max_file_size_mb: int = 200
    watcher_enabled: bool = True
    model_profile: str = "lightweight"


def load_settings(path: Path) -> Settings:
    if not path.exists():
        return Settings()
    raw: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    version = raw.get("version", 0)
    if version != SETTINGS_VERSION:
        raise ValueError(f"Unsupported settings version: {version}")
    allowed = {key: value for key, value in raw.items() if key in Settings.__dataclass_fields__}
    settings = Settings(**allowed)
    if not 1 <= settings.max_file_size_mb <= 10_240:
        raise ValueError("max_file_size_mb must be between 1 and 10240")
    if settings.model_profile not in {"lightweight", "balanced", "quality"}:
        raise ValueError("Unknown model_profile")
    return settings


def save_settings(path: Path, settings: Settings) -> None:
    if settings.version != SETTINGS_VERSION:
        raise ValueError("Cannot save an unsupported settings version")
    if not 1 <= settings.max_file_size_mb <= 10_240:
        raise ValueError("max_file_size_mb must be between 1 and 10240")
    if settings.model_profile not in {"lightweight", "balanced", "quality"}:
        raise ValueError("Unknown model_profile")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(asdict(settings), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)
