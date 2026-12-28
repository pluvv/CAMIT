"""Desktop application entry point."""

from __future__ import annotations

import logging
import sys

from camit import __version__
from camit.paths import AppPaths


def configure_logging(paths: AppPaths) -> None:
    paths.ensure()
    logging.basicConfig(
        filename=paths.log_dir / "camit.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )


def main() -> int:
    """Launch the PySide6 desktop shell."""
    try:
        from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget
    except ImportError:
        print("CAMIT desktop dependencies are missing. Install with: pip install -e .")
        return 2

    paths = AppPaths.default()
    configure_logging(paths)
    logging.getLogger(__name__).info("Starting CAMIT %s", __version__)

    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle(f"CAMIT — Contextual AI Multimodal Intelligence Technology")
    window.resize(1100, 720)

    central = QWidget()
    layout = QVBoxLayout(central)
    heading = QLabel("CAMIT")
    heading.setObjectName("appHeading")
    subtitle = QLabel("Local-first search across your files and media")
    status = QLabel("Foundation build · indexing is not yet enabled")
    layout.addWidget(heading)
    layout.addWidget(subtitle)
    layout.addStretch(1)
    layout.addWidget(status)
    window.setCentralWidget(central)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
