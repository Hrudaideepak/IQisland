"""Tests for core.settings.Settings."""

import pytest

from core.settings import DEFAULT_SETTINGS, Settings


def test_defaults_present():
    s = Settings()
    assert s.get("music_volume") == DEFAULT_SETTINGS["music_volume"]
    assert s.get("hints_enabled") is True


def test_set_and_get():
    s = Settings()
    s.set("music_volume", 0.5)
    assert s.get("music_volume") == 0.5


def test_unknown_key_rejected():
    s = Settings()
    with pytest.raises(KeyError):
        s.set("musc_volume", 0.5)  # typo must not silently succeed


def test_volume_validation():
    s = Settings()
    for bad in (-0.1, 1.1, "loud"):
        with pytest.raises((ValueError, TypeError)):
            s.set("sfx_volume", bad)


def test_bool_validation():
    s = Settings()
    with pytest.raises(ValueError):
        s.set("hints_enabled", "yes")


def test_save_load_round_trip(tmp_path):
    s = Settings()
    s.set("language", "es")
    path = tmp_path / "settings.json"
    s.save(path)

    loaded = Settings.load(path)
    assert loaded.get("language") == "es"


def test_load_missing_file_falls_back_to_defaults(tmp_path):
    s = Settings.load(tmp_path / "absent.json")
    assert s.as_dict() == DEFAULT_SETTINGS


def test_load_ignores_invalid_saved_values(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        '{"music_volume": 42, "language": "fr", "bogus_key": 1}',
        encoding="utf-8",
    )
    s = Settings.load(path)
    assert s.get("music_volume") == DEFAULT_SETTINGS["music_volume"]  # invalid -> default
    assert s.get("language") == "fr"  # valid -> kept
    assert s.get("bogus_key") is None
