import json

import pytest

from camit.settings import Settings, load_settings, save_settings


def test_missing_settings_returns_defaults(tmp_path):
    settings = load_settings(tmp_path / "settings.json")
    assert settings.model_profile == "lightweight"
    assert settings.indexed_roots == []


def test_settings_round_trip(tmp_path):
    path = tmp_path / "nested" / "settings.json"
    original = Settings(indexed_roots=["C:/Users/example/Documents"])
    save_settings(path, original)
    assert load_settings(path) == original


def test_unknown_settings_version_is_rejected(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"version": 999}), encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported settings version"):
        load_settings(path)


def test_invalid_model_profile_is_rejected(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"version": 1, "model_profile": "unknown"}), encoding="utf-8")
    with pytest.raises(ValueError, match="Unknown model_profile"):
        load_settings(path)


def test_invalid_file_size_is_rejected_on_save(tmp_path):
    with pytest.raises(ValueError, match="max_file_size_mb"):
        save_settings(tmp_path / "settings.json", Settings(max_file_size_mb=0))
