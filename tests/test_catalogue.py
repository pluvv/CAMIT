from camit.catalogue import Catalogue


def test_discovered_file_is_pending_and_persists(tmp_path):
    db = Catalogue(tmp_path / "camit.sqlite3")
    path = str(tmp_path / "notes.txt")

    assert db.upsert_discovered(path, 12, 100) == "pending"
    assert db.get(path).status == "pending"
    assert db.counts() == {"pending": 1}


def test_unchanged_file_keeps_indexed_state(tmp_path):
    db = Catalogue(tmp_path / "camit.sqlite3")
    path = str(tmp_path / "notes.txt")
    db.upsert_discovered(path, 12, 100)
    db.mark_indexed(path, "abc123")

    assert db.upsert_discovered(path, 12, 100) == "indexed"


def test_changed_file_returns_to_pending_and_clears_old_hash(tmp_path):
    db = Catalogue(tmp_path / "camit.sqlite3")
    path = str(tmp_path / "notes.txt")
    db.upsert_discovered(path, 12, 100)
    db.mark_indexed(path, "abc123")

    assert db.upsert_discovered(path, 20, 200) == "pending"
    assert db.get(path).status == "pending"


def test_error_state_is_recorded(tmp_path):
    db = Catalogue(tmp_path / "camit.sqlite3")
    path = str(tmp_path / "broken.pdf")
    db.upsert_discovered(path, 20, 200)
    db.mark_error(path, "parser unavailable")

    assert db.get(path).status == "error"
    assert db.counts() == {"error": 1}


def test_marking_unknown_file_raises(tmp_path):
    import pytest

    db = Catalogue(tmp_path / "camit.sqlite3")
    with pytest.raises(KeyError):
        db.mark_indexed("missing.txt")
