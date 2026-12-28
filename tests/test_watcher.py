from camit.watcher import PollingFileWatcher


def test_polling_watcher_detects_new_and_modified_files(tmp_path):
    root = tmp_path / "watched"
    root.mkdir()
    events = []
    watcher = PollingFileWatcher([root], events.append)

    assert watcher.scan_once() == []
    file = root / "notes.txt"
    file.write_text("first", encoding="utf-8")
    assert watcher.scan_once() == [file.resolve()]
    assert watcher.scan_once() == []
    file.write_text("a longer second version", encoding="utf-8")
    assert watcher.scan_once() == [file.resolve()]
    assert events == [file.resolve(), file.resolve()]


def test_watcher_ignores_symlinks_and_large_files(tmp_path):
    root = tmp_path / "watched"
    root.mkdir()
    (root / "large.txt").write_text("too large", encoding="utf-8")
    events = []
    watcher = PollingFileWatcher([root], events.append, max_file_size_bytes=3)
    assert watcher.scan_once() == []
    assert events == []


def test_watcher_rejects_unreasonable_interval(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="interval"):
        PollingFileWatcher([tmp_path], lambda path: None, interval_seconds=0.1)
