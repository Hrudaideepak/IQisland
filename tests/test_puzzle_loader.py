"""Tests for puzzles.puzzle_loader.PuzzleLoader."""

import pytest

from puzzles.base_puzzle import BasePuzzle
from puzzles.puzzle_loader import PuzzleLoader


def test_loads_each_shipped_puzzle():
    loader = PuzzleLoader()
    for pid in (
        "tutorial_logic", "logic_001", "logic_002",
        "memory_001", "memory_002",
        "tutorial_spatial", "spatial_001", "spatial_002",
        "word_001", "word_002",
    ):
        puzzle = loader.load(pid)
        assert isinstance(puzzle, BasePuzzle)
        assert puzzle.is_loaded


def test_unknown_puzzle_raises():
    loader = PuzzleLoader()
    with pytest.raises(FileNotFoundError):
        loader.load("does_not_exist")


def test_id_mismatch_rejected(tmp_path):
    (tmp_path / "wrong.json").write_text(
        '{"puzzle_id": "other", "type": "word", '
        '"scrambled": "ABC", "solutions": ["cab"]}',
        encoding="utf-8",
    )
    loader = PuzzleLoader(tmp_path)
    with pytest.raises(ValueError, match="mismatch"):
        loader.load("wrong")


def test_missing_type_rejected(tmp_path):
    (tmp_path / "notype.json").write_text('{"puzzle_id": "notype"}', encoding="utf-8")
    loader = PuzzleLoader(tmp_path)
    with pytest.raises(ValueError, match="type"):
        loader.load("notype")


def test_cache_returns_same_instance():
    loader = PuzzleLoader()
    assert loader.load("word_001") is loader.load("word_001")


def test_every_map_node_puzzle_exists():
    """location_data.json must never reference a missing puzzle file."""
    import json
    from pathlib import Path

    root = Path(__file__).parent.parent
    nodes = json.loads((root / "data" / "location_data.json").read_text())["nodes"]
    loader = PuzzleLoader()
    for node in nodes:
        if node.get("puzzle_id"):
            loader.load(node["puzzle_id"])  # raises if missing/invalid
