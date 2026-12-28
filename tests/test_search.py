import pytest

from camit.search import SearchIndex


def test_search_returns_matching_document(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("C:/docs/plan.md", "plan.md", "CAMIT semantic document retrieval")
    results = search.search("semantic retrieval")

    assert len(results) == 1
    assert results[0].path == "C:/docs/plan.md"
    assert results[0].title == "plan.md"
    assert "semantic" in results[0].snippet.lower()


def test_search_requires_all_terms(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("one.txt", "one.txt", "alpha beta")
    assert search.search("alpha missing") == []


def test_search_empty_or_punctuation_query_is_safe(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("one.txt", "one.txt", "alpha beta")
    assert search.search("") == []
    assert search.search("!!! ***") == []


def test_search_input_cannot_inject_fts_operators(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("one.txt", "one.txt", "alpha beta")
    assert search.search('" OR *') == []


def test_search_limit_is_validated(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    with pytest.raises(ValueError, match="limit"):
        search.search("alpha", limit=0)


def test_upsert_replaces_old_content_and_remove_deletes_it(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("one.txt", "one.txt", "old phrase")
    search.upsert("one.txt", "one.txt", "new phrase")
    assert search.search("old") == []
    assert len(search.search("new")) == 1
    search.remove("one.txt")
    assert search.search("new") == []
    assert search.count() == 0
