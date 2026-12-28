from camit.discovery import discover_files


def test_discovers_regular_files(tmp_path):
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "b.txt").write_text("world", encoding="utf-8")

    found = list(discover_files(tmp_path))
    assert {item.path.name for item in found} == {"a.txt", "b.txt"}


def test_excluded_directory_is_not_scanned(tmp_path):
    (tmp_path / "keep.txt").write_text("keep", encoding="utf-8")
    excluded = tmp_path / "private"
    excluded.mkdir()
    (excluded / "secret.txt").write_text("secret", encoding="utf-8")

    found = list(discover_files(tmp_path, excluded_paths=[excluded]))
    assert [item.path.name for item in found] == ["keep.txt"]


def test_oversized_files_are_skipped(tmp_path):
    (tmp_path / "small.txt").write_text("ok", encoding="utf-8")
    (tmp_path / "large.txt").write_text("too large", encoding="utf-8")

    found = list(discover_files(tmp_path, max_file_size_bytes=3))
    assert [item.path.name for item in found] == ["small.txt"]


def test_non_directory_root_is_rejected(tmp_path):
    import pytest

    file_path = tmp_path / "file.txt"
    file_path.write_text("x", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        list(discover_files(file_path))

def test_generated_and_dependency_directories_are_skipped(tmp_path):
    (tmp_path / "notes.txt").write_text("keep", encoding="utf-8")
    generated = tmp_path / "node_modules"
    generated.mkdir()
    (generated / "package.js").write_text("do not index", encoding="utf-8")
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    (cache / "module.pyc").write_bytes(b"compiled")

    found = list(discover_files(tmp_path))
    assert [item.path.name for item in found] == ["notes.txt"]
