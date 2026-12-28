"""Centralized application data paths."""

from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_path, user_log_path


@dataclass(frozen=True, slots=True)
class AppPaths:
    """Filesystem locations owned by CAMIT."""

    data_dir: Path
    log_dir: Path

    @classmethod
    def default(cls) -> "AppPaths":
        return cls(
            data_dir=Path(user_data_path("CAMIT", "CAMIT")),
            log_dir=Path(user_log_path("CAMIT", "CAMIT")),
        )

    @property
    def database(self) -> Path:
        return self.data_dir / "camit.sqlite3"

    @property
    def index_dir(self) -> Path:
        return self.data_dir / "index"

    @property
    def cache_dir(self) -> Path:
        return self.data_dir / "cache"

    def ensure(self) -> None:
        """Create CAMIT-owned directories; never create or modify indexed roots."""
        for path in (self.data_dir, self.log_dir, self.index_dir, self.cache_dir):
            path.mkdir(parents=True, exist_ok=True)
