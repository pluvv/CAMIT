from camit.indexer import TextIndexer


def test_indexer_discovers_indexes_and_searches_text(tmp_path):
    root = tmp_path / "documents"
    root.mkdir()
    (root / "design.md").write_text(
        "CAMIT architecture uses local semantic retrieval.", encoding="utf-8"
    )
    (root / "source.py").write_text(
        "def start_camit():\n    return 'local application'\n", encoding="utf-8"
    )

    indexer = TextIndexer(tmp_path / "camit.sqlite3")
    report = indexer.index_roots([root])

    assert report.discovered == 2
    assert report.indexed == 2
    assert report.errors == 0
    assert indexer.search.search("semantic retrieval")[0].title == "design.md"


def test_second_index_run_skips_unchanged_files(tmp_path):
    root = tmp_path / "documents"
    root.mkdir()
    (root / "notes.txt").write_text("first version", encoding="utf-8")
    indexer = TextIndexer(tmp_path / "camit.sqlite3")

    first = indexer.index_roots([root])
    second = indexer.index_roots([root])

    assert first.indexed == 1
    assert second.indexed == 0
    assert second.skipped == 1


def test_changed_file_is_reindexed(tmp_path):
    root = tmp_path / "documents"
    root.mkdir()
    file = root / "notes.txt"
    file.write_text("original contents", encoding="utf-8")
    indexer = TextIndexer(tmp_path / "camit.sqlite3")
    indexer.index_roots([root])

    file.write_text("updated contents", encoding="utf-8")
    report = indexer.index_roots([root])

    assert report.indexed == 1
    assert indexer.search.search("updated")


def test_excluded_path_is_never_indexed(tmp_path):
    root = tmp_path / "documents"
    private = root / "private"
    private.mkdir(parents=True)
    (private / "secret.txt").write_text("private phrase", encoding="utf-8")
    indexer = TextIndexer(tmp_path / "camit.sqlite3")

    report = indexer.index_roots([root], excluded_paths=[private])

    assert report.discovered == 0
    assert indexer.search.search("private") == []
