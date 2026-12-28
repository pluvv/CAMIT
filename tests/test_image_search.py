from camit.image_search import LocalCLIPSearch


class FakeClipModel:
    def encode(self, items, **kwargs):
        vectors = []
        for item in items:
            if isinstance(item, str):
                vectors.append([1.0, 0.0] if "cat" in item.lower() else [0.0, 1.0])
            else:
                vectors.append([1.0, 0.0])
        return vectors


def test_local_clip_search_indexes_image_and_retrieves_by_text(tmp_path):
    image_module = __import__("pytest").importorskip("PIL.Image")
    model_dir = tmp_path / "model"
    model_dir.mkdir()
    image_path = tmp_path / "cat.png"
    image_module.new("RGB", (16, 16), color="white").save(image_path)
    search = LocalCLIPSearch(tmp_path / "index.sqlite3", model_dir)
    search._model = FakeClipModel()

    search.index_image(image_path)
    results = search.search("cat")

    assert len(results) == 1
    assert results[0].path == str(image_path.resolve())


def test_local_clip_search_rejects_missing_model(tmp_path):
    import pytest

    with pytest.raises(FileNotFoundError, match="model directory"):
        LocalCLIPSearch(tmp_path / "index.sqlite3", tmp_path / "missing")
