"""Tests for the utils package helpers."""

import pytest

from utils.json_loader import load_json, load_json_or_default
from utils.math_utils import clamp, grid_distance, lerp


class TestClamp:
    def test_within_range(self):
        assert clamp(5, 0, 10) == 5

    def test_out_of_range(self):
        assert clamp(-5, 0, 10) == 0
        assert clamp(15, 0, 10) == 10

    def test_inverted_range_raises(self):
        with pytest.raises(ValueError):
            clamp(1, 10, 0)


class TestLerp:
    def test_endpoints(self):
        assert lerp(0, 10, 0) == 0
        assert lerp(0, 10, 1) == 10

    def test_midpoint(self):
        assert lerp(0, 10, 0.5) == 5

    def test_t_is_clamped(self):
        assert lerp(0, 10, 2.0) == 10


class TestGridDistance:
    def test_manhattan(self):
        assert grid_distance((0, 0), (3, 4)) == 7
        assert grid_distance((2, 2), (2, 2)) == 0


class TestJsonLoader:
    def test_loads_valid_file(self, tmp_path):
        path = tmp_path / "ok.json"
        path.write_text('{"a": 1}', encoding="utf-8")
        assert load_json(path) == {"a": 1}

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            load_json(tmp_path / "absent.json")

    def test_empty_file_raises_descriptive_error(self, tmp_path):
        path = tmp_path / "empty.json"
        path.write_text("", encoding="utf-8")
        with pytest.raises(ValueError, match="empty"):
            load_json(path)

    def test_invalid_json_raises_descriptive_error(self, tmp_path):
        path = tmp_path / "broken.json"
        path.write_text("{not json", encoding="utf-8")
        with pytest.raises(ValueError, match="Invalid JSON"):
            load_json(path)

    def test_load_or_default(self, tmp_path):
        assert load_json_or_default(tmp_path / "absent.json", default={}) == {}
