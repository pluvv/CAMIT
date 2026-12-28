import pytest

from camit.embeddings import SemanticSearch, split_text


class FakeEmbeddingProvider:
    """Tiny deterministic provider for testing the vector pipeline."""

    def encode(self, texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append(
                [
                    float("python" in lowered or "snake" in lowered),
                    float("space" in lowered or "planet" in lowered),
                    float("music" in lowered or "song" in lowered),
                ]
            )
        return vectors


def test_split_text_respects_chunk_limit():
    chunks = split_text("a" * 2500, max_chars=500)
    assert [len(chunk) for chunk in chunks] == [500, 500, 500, 500, 500]


def test_split_text_rejects_unreasonably_small_limit():
    with pytest.raises(ValueError, match="at least 100"):
        split_text("text", max_chars=20)


def test_semantic_search_returns_most_similar_document(tmp_path):
    semantic = SemanticSearch(tmp_path / "db.sqlite3", FakeEmbeddingProvider())
    semantic.index("python.md", "Python is a programming language.")
    semantic.index("space.md", "A planet orbits a star in space.")
    semantic.index("music.md", "A song has rhythm and melody.")

    results = semantic.search("snake language")
    assert results[0].path == "python.md"
    assert results[0].score > results[-1].score


def test_reindex_replaces_old_document_vectors(tmp_path):
    semantic = SemanticSearch(tmp_path / "db.sqlite3", FakeEmbeddingProvider())
    semantic.index("topic.md", "Python programming")
    semantic.index("topic.md", "Music and song")
    assert semantic.search("python")[0].score == 0.0
    assert semantic.search("song")[0].score > 0.9


def test_semantic_search_empty_query_returns_no_results(tmp_path):
    semantic = SemanticSearch(tmp_path / "db.sqlite3", FakeEmbeddingProvider())
    assert semantic.search("   ") == []


def test_vector_store_rejects_zero_vectors(tmp_path):
    from camit.embeddings import EmbeddingStore

    store = EmbeddingStore(tmp_path / "db.sqlite3")
    with pytest.raises(ValueError, match="cannot be zero"):
        store.upsert_document("x.txt", ["text"], [[0.0, 0.0]])
