import json
import sqlite3\nfrom pathlib import Path

import pytest

from camit.catalogue import Catalogue\nfrom camit.maintenance import backup_database, export_search_results, restore_database
from camit.search import SearchIndex, SearchResult


def test_backup_and_restore_round_trip(tmp_path):
    database = tmp_path / "source.sqlite3"
    index = SearchIndex(database)
    Catalogue(database)
    index.upsert("alpha.txt", "alpha.txt", "backup restore content")
    backup = tmp_path / "backups" / "camit-backup.sqlite3"
    backup_database(database, backup)

    restored = tmp_path / "restored.sqlite3"
    restore_database(backup, restored)

    assert SearchIndex(restored).search("backup restore")[0].path == "alpha.txt"


def test_backup_rejects_same_source_and_destination(tmp_path):
    database = tmp_path / "db.sqlite3"
    SearchIndex(database)
    with pytest.raises(ValueError, match="must differ"):
        backup_database(database, database)


def test_restore_rejects_corrupt_backup_without_replacing_target(tmp_path):
    backup = tmp_path / "broken.sqlite3"
    with sqlite3.connect(backup) as connection:
        connection.execute("CREATE TABLE broken(value TEXT)")
        connection.execute("INSERT INTO broken VALUES ('not a CAMIT index')")
    target = tmp_path / "target.sqlite3"
    SearchIndex(target).upsert("keep.txt", "keep.txt", "preserve existing")

    with pytest.raises(sqlite3.DatabaseError, match="corrupt"):
        restore_database(backup, target)

    assert SearchIndex(target).search("preserve")[0].path == "keep.txt"


def test_export_results_to_json_and_csv(tmp_path):
    results = [SearchResult("a.txt", "a.txt", "matched snippet", -1.25)]
    json_path = tmp_path / "results.json"
    csv_path = tmp_path / "results.csv"

    export_search_results(results, json_path)
    export_search_results(results, csv_path)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data[0]["path"] == "a.txt"
    assert "matched snippet" in csv_path.read_text(encoding="utf-8-sig")


def test_export_rejects_unknown_format(tmp_path):
    with pytest.raises(ValueError, match="CSV or JSON"):
        export_search_results([], tmp_path / "results.xml")

def test_find_duplicate_extracted_content(tmp_path):
    from camit.indexer import TextIndexer
    from camit.maintenance import find_duplicate_content

    root = tmp_path / "docs"
    root.mkdir()
    (root / "first.txt").write_text("same searchable content", encoding="utf-8")
    (root / "second.md").write_text("same searchable content", encoding="utf-8")
    (root / "different.txt").write_text("different", encoding="utf-8")
    database = tmp_path / "camit.sqlite3"

    TextIndexer(database).index_roots([root])
    groups = find_duplicate_content(database)

    assert len(groups) == 1
    assert len(groups[0].paths) == 2
    assert {Path(path).name for path in groups[0].paths} == {"first.txt", "second.md"}
