from camit.cli import main


def test_cli_index_search_and_status(tmp_path, capsys):
    root = tmp_path / "documents"
    root.mkdir()
    (root / "guide.md").write_text(
        "CAMIT local document discovery workflow", encoding="utf-8"
    )
    database = tmp_path / "camit.sqlite3"

    assert main(["index", str(root), "--database", str(database)]) == 0
    indexed_output = capsys.readouterr().out
    assert "Indexed: 1" in indexed_output

    assert main(["search", "document discovery", "--database", str(database)]) == 0
    search_output = capsys.readouterr().out
    assert "guide.md" in search_output

    assert main(["status", "--database", str(database)]) == 0
    status_output = capsys.readouterr().out
    assert "Searchable documents: 1" in status_output


def test_cli_backup_and_restore(tmp_path, capsys):
    root = tmp_path / "docs"
    root.mkdir()
    (root / "notes.txt").write_text("restore verification", encoding="utf-8")
    database = tmp_path / "source.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    restored = tmp_path / "restored.sqlite3"

    assert main(["index", str(root), "--database", str(database)]) == 0
    assert main(["backup", str(backup), "--database", str(database)]) == 0
    assert main(["restore", str(backup), "--database", str(restored)]) == 0
    assert main(["search", "verification", "--database", str(restored)]) == 0
    assert "notes.txt" in capsys.readouterr().out


def test_cli_rejects_invalid_file_size(tmp_path, capsys):
    root = tmp_path / "docs"
    root.mkdir()
    assert main(["index", str(root), "--max-file-size-mb", "0"]) == 2
    assert "must be positive" in capsys.readouterr().err
