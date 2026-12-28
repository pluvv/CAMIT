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


def test_search_filters_by_extension_and_path(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("C:/work/notes/plan.md", "plan.md", "project architecture notes")
    search.upsert("C:/work/code/plan.py", "plan.py", "project architecture code")
    search.upsert("C:/private/plan.md", "plan.md", "project architecture private")
    assert {item.path for item in search.search("project", extension="md")} == {
        "C:/work/notes/plan.md",
        "C:/private/plan.md",
    }
    assert {item.path for item in search.search("project", path_contains="work")} == {
        "C:/work/notes/plan.md",
        "C:/work/code/plan.py",
    }


def test_search_path_filter_escapes_like_wildcards(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    search.upsert("C:/work_1/notes.txt", "notes.txt", "unique phrase")
    search.upsert("C:/workX1/notes.txt", "notes.txt", "unique phrase")
    assert [item.path for item in search.search("unique", path_contains="work_1")] == [
        "C:/work_1/notes.txt"
    ]


def test_search_rejects_invalid_extension_filter(tmp_path):
    search = SearchIndex(tmp_path / "db.sqlite3")
    with pytest.raises(ValueError, match="extension"):
        search.search("alpha", extension="../txt")
