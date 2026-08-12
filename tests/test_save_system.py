"""Tests for core.save_system.SaveSystem."""

import json

import pytest

from core.save_system import SAVE_VERSION, SaveSystem


def test_save_and_load_round_trip(tmp_path):
    saves = SaveSystem(tmp_path)
    saves.save("slot1", {"stats": {"hunger": 80}, "day": 3})
    assert saves.load("slot1") == {"stats": {"hunger": 80}, "day": 3}


def test_save_writes_version_header_and_cleans_up_tmp(tmp_path):
    saves = SaveSystem(tmp_path)
    saves.save("slot1", {"x": 1})
    payload = json.loads((tmp_path / "slot1.json").read_text(encoding="utf-8"))
    assert payload["version"] == SAVE_VERSION
    assert not (tmp_path / "slot1.json.tmp").exists()


def test_load_missing_slot_raises(tmp_path):
    saves = SaveSystem(tmp_path)
    with pytest.raises(FileNotFoundError):
        saves.load("nope")


def test_exists_and_delete(tmp_path):
    saves = SaveSystem(tmp_path)
    assert not saves.exists("slot1")
    saves.save("slot1", {})
    assert saves.exists("slot1")
    assert saves.delete("slot1")
    assert not saves.delete("slot1")  # already gone
    assert not saves.exists("slot1")


def test_slot_name_traversal_rejected(tmp_path):
    saves = SaveSystem(tmp_path)
    with pytest.raises(ValueError):
        saves.save("../evil", {})
    with pytest.raises(ValueError):
        saves.load("")


def test_newer_save_version_rejected(tmp_path):
    path = tmp_path / "slot1.json"
    path.write_text(json.dumps({"version": SAVE_VERSION + 1, "data": {}}))
    saves = SaveSystem(tmp_path)
    with pytest.raises(ValueError):
        saves.load("slot1")
