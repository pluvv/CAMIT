"""Desktop application entry point and first usable search workflow."""

from __future__ import annotations

import logging
import sqlite3
import sys
from pathlib import Path

from camit import __version__
from camit.catalogue import Catalogue
from camit.paths import AppPaths
from camit.search import SearchIndex
from camit.settings import Settings, load_settings, save_settings


def configure_logging(paths: AppPaths) -> None:
    paths.ensure()
    logging.basicConfig(
        filename=paths.log_dir / "camit.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )


def main() -> int:
    """Launch the CAMIT desktop application."""
    try:
        from PySide6.QtCore import Qt, QThread, QUrl, Signal
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtWidgets import (
            QApplication,
            QFileDialog,
            QHBoxLayout,
            QLabel,
            QLineEdit,
            QListWidget,
            QListWidgetItem,
            QMainWindow,
            QMessageBox,
            QPushButton,
            QVBoxLayout,
            QWidget,
        )
    except ImportError:
        print('CAMIT desktop dependencies are missing. Install with: pip install -e ".[desktop]"')
        return 2

    paths = AppPaths.default()
    configure_logging(paths)
    logger = logging.getLogger(__name__)
    logger.info("Starting CAMIT %s", __version__)
    Catalogue(paths.database)
    SearchIndex(paths.database)

    class IndexWorker(QThread):
        completed = Signal(object)
        failed = Signal(str)

        def __init__(self, roots: list[Path], database: Path) -> None:
            super().__init__()
            self.roots = roots
            self.database = database

        def run(self) -> None:
            try:
                from camit.indexer import TextIndexer

                report = TextIndexer(self.database).index_roots(self.roots)
                self.completed.emit(report)
            except Exception as exc:  # Report worker failures to the visible UI.
                logger.exception("Indexing worker failed")
                self.failed.emit(str(exc))

    app = QApplication(sys.argv)
    settings_path = paths.data_dir / "settings.json"
    try:
        settings = load_settings(settings_path)
    except (OSError, ValueError) as exc:
        logger.exception("Could not load settings")
        settings = Settings()
        QMessageBox.warning(
            None, "CAMIT settings", f"Settings could not be loaded. Defaults are active.\n{exc}"
        )

    window = QMainWindow()
    window.setWindowTitle("CAMIT — Contextual AI Multimodal Intelligence Technology")
    window.resize(1120, 760)

    central = QWidget()
    layout = QVBoxLayout(central)
    heading = QLabel("CAMIT")
    heading.setObjectName("appHeading")
    subtitle = QLabel("Private, local-first search across your files")
    layout.addWidget(heading)
    layout.addWidget(subtitle)

    roots_label = QLabel("Indexed folders")
    layout.addWidget(roots_label)
    roots_list = QListWidget()
    for root in settings.indexed_roots:
        roots_list.addItem(root)
    layout.addWidget(roots_list)

    root_buttons = QHBoxLayout()
    add_root_button = QPushButton("Add folder")
    remove_root_button = QPushButton("Remove selected")
    index_button = QPushButton("Index folders")
    root_buttons.addWidget(add_root_button)
    root_buttons.addWidget(remove_root_button)
    root_buttons.addWidget(index_button)
    layout.addLayout(root_buttons)

    search_row = QHBoxLayout()
    query_input = QLineEdit()
    query_input.setPlaceholderText("Search the contents of your indexed files…")
    extension_input = QLineEdit()
    extension_input.setPlaceholderText("Type (e.g. pdf)")
    extension_input.setMaximumWidth(150)
    path_input = QLineEdit()
    path_input.setPlaceholderText("Folder/path contains…")
    search_button = QPushButton("Search")
    export_button = QPushButton("Export results")
    search_row.addWidget(query_input, 1)
    search_row.addWidget(extension_input)
    search_row.addWidget(path_input, 1)
    search_row.addWidget(search_button)
    search_row.addWidget(export_button)
    layout.addLayout(search_row)

    results = QListWidget()
    results.setAlternatingRowColors(True)
    layout.addWidget(results, 1)
    status = QLabel("Ready · Text search supports common text and source-code files.")
    layout.addWidget(status)
    window.setCentralWidget(central)

    worker: IndexWorker | None = None
    last_results = []

    def persist_roots() -> None:
        settings.indexed_roots = [
            roots_list.item(i).text() for i in range(roots_list.count())
        ]
        try:
            save_settings(settings_path, settings)
        except OSError as exc:
            logger.exception("Could not save settings")
            QMessageBox.warning(window, "CAMIT settings", str(exc))

    def add_root() -> None:
        selected = QFileDialog.getExistingDirectory(window, "Choose a folder to index")
        if not selected:
            return
        normalized = str(Path(selected).resolve())
        existing = {
            str(Path(roots_list.item(i).text()).resolve())
            for i in range(roots_list.count())
        }
        if normalized not in existing:
            roots_list.addItem(normalized)
            persist_roots()

    def remove_root() -> None:
        row = roots_list.currentRow()
        if row >= 0:
            roots_list.takeItem(row)
            persist_roots()

    def show_search_results() -> None:
        nonlocal last_results
        query = query_input.text().strip()
        if not query:
            status.setText("Enter a search query.")
            return
        try:
            from camit.search import SearchIndex

            matches = SearchIndex(paths.database).search(
                query,
                extension=extension_input.text().strip() or None,
                path_contains=path_input.text().strip() or None,
            )
        except Exception as exc:
            logger.exception("Search failed")
            QMessageBox.critical(window, "Search failed", str(exc))
            return
        last_results = matches
        results.clear()
        for match in matches:
            item = QListWidgetItem(f"{match.title}\n{match.snippet}\n{match.path}")
            item.setData(Qt.ItemDataRole.UserRole, match.path)
            results.addItem(item)
        status.setText(f"{len(matches)} result(s) for “{query}”")

    def open_result(item: QListWidgetItem) -> None:
        file_path = item.data(Qt.ItemDataRole.UserRole)
        if file_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(file_path)))

    def export_results() -> None:
        if not last_results:
            status.setText("Run a search before exporting results.")
            return
        destination, selected_filter = QFileDialog.getSaveFileName(
            window,
            "Export search results",
            "camit-search-results.csv",
            "CSV files (*.csv);;JSON files (*.json)",
        )
        if not destination:
            return
        try:
            from camit.maintenance import export_search_results

            file_format = "json" if selected_filter.startswith("JSON") else "csv"
            export_search_results(last_results, Path(destination), format=file_format)
            status.setText(f"Exported {len(last_results)} result(s).")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(window, "Export failed", str(exc))

    def backup_index() -> None:
        destination, _ = QFileDialog.getSaveFileName(
            window, "Back up CAMIT index", "camit-backup.sqlite3", "SQLite backup (*.sqlite3)"
        )
        if not destination:
            return
        try:
            from camit.maintenance import backup_database

            backup_database(paths.database, Path(destination))
            status.setText("Index backup completed.")
        except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
            QMessageBox.critical(window, "Backup failed", str(exc))

    def restore_index() -> None:
        if worker is not None and worker.isRunning():
            QMessageBox.warning(
                window, "Indexing in progress", "Stop indexing before restoring a backup."
            )
            return
        source, _ = QFileDialog.getOpenFileName(
            window, "Restore CAMIT index", "", "SQLite backup (*.sqlite3 *.db)"
        )
        if not source:
            return
        answer = QMessageBox.question(
            window,
            "Replace local index?",
            "This replaces CAMIT's current catalogue and search index. "
            "The application should not be indexing during restore. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            from camit.maintenance import restore_database

            restore_database(Path(source), paths.database)
            status.setText("Index restored. Run a search to verify its contents.")
        except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
            QMessageBox.critical(window, "Restore failed", str(exc))

    def start_indexing() -> None:
        nonlocal worker
        roots = [Path(roots_list.item(i).text()) for i in range(roots_list.count())]
        if not roots:
            status.setText("Add at least one folder before indexing.")
            return
        if worker is not None and worker.isRunning():
            return
        persist_roots()
        index_button.setEnabled(False)
        status.setText("Indexing folders…")
        worker = IndexWorker(roots, paths.database)
        worker.completed.connect(index_complete)
        worker.failed.connect(index_failed)
        worker.start()

    def index_complete(report: object) -> None:
        index_button.setEnabled(True)
        status.setText(
            f"Indexing complete · {report.indexed} indexed · "
            f"{report.skipped} skipped · {report.errors} errors"
        )

    def index_failed(message: str) -> None:
        index_button.setEnabled(True)
        status.setText("Indexing failed.")
        QMessageBox.critical(window, "Indexing failed", message)

    add_root_button.clicked.connect(add_root)
    remove_root_button.clicked.connect(remove_root)
    index_button.clicked.connect(start_indexing)
    search_button.clicked.connect(show_search_results)
    export_button.clicked.connect(export_results)
    query_input.returnPressed.connect(show_search_results)
    results.itemDoubleClicked.connect(open_result)

    index_menu = window.menuBar().addMenu("Index")
    backup_action = index_menu.addAction("Back up index…")
    restore_action = index_menu.addAction("Restore index…")
    backup_action.triggered.connect(backup_index)
    restore_action.triggered.connect(restore_index)

    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
