from camit.paths import AppPaths


def test_paths_are_scoped_under_data_directory(tmp_path):
    paths = AppPaths(data_dir=tmp_path / "data", log_dir=tmp_path / "logs")
    assert paths.database == tmp_path / "data" / "camit.sqlite3"
    assert paths.index_dir == tmp_path / "data" / "index"
    assert paths.cache_dir == tmp_path / "data" / "cache"


def test_ensure_creates_only_camit_directories(tmp_path):
    indexed_root = tmp_path / "my-documents"
    indexed_root.mkdir()
    marker = indexed_root / "keep.txt"
    marker.write_text("untouched", encoding="utf-8")

    paths = AppPaths(data_dir=tmp_path / "app-data", log_dir=tmp_path / "logs")
    paths.ensure()

    assert paths.database.parent.is_dir()
    assert paths.index_dir.is_dir()
    assert paths.cache_dir.is_dir()
    assert marker.read_text(encoding="utf-8") == "untouched"
