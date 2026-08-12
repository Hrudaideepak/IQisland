"""Tests for puzzles.spatial_puzzle.SpatialPuzzle."""

import json
from pathlib import Path

import pytest

from puzzles.spatial_puzzle import SpatialPuzzle

DATA = {
    "rows": 1,
    "cols": 2,
    "tiles": [
        {"type": "straight", "solution_rotation": 90, "start_rotation": 0},
        {"type": "corner", "solution_rotation": 180, "start_rotation": 90},
    ],
    "hints": ["h1"],
    "reward": {"energy": 15},
}


def test_load_and_init_state_uses_start_rotations():
    puzzle = SpatialPuzzle("s1")
    puzzle.load(DATA)
    assert puzzle.get_user_init_state() == [0, 90]


def test_check_solution_matches_mod_360():
    puzzle = SpatialPuzzle("s1")
    puzzle.load(DATA)
    assert puzzle.check_solution([90, 180])
    assert puzzle.check_solution([450, -180])  # 450 % 360 == 90, -180 % 360 == 180
    assert not puzzle.check_solution([0, 180])
    assert not puzzle.check_solution([90])  # wrong length
    assert not puzzle.check_solution("90,180")  # wrong type


def test_load_rejects_bad_dimensions():
    puzzle = SpatialPuzzle("s1")
    with pytest.raises(ValueError):
        puzzle.load({"rows": 0, "cols": 2, "tiles": []})


def test_load_rejects_wrong_tile_count():
    puzzle = SpatialPuzzle("s1")
    with pytest.raises(ValueError):
        puzzle.load({"rows": 2, "cols": 2, "tiles": DATA["tiles"]})


def test_load_rejects_tile_missing_solution():
    puzzle = SpatialPuzzle("s1")
    with pytest.raises(ValueError):
        puzzle.load({
            "rows": 1,
            "cols": 1,
            "tiles": [{"type": "straight"}],
        })


@pytest.mark.parametrize(
    "filename",
    ["tutorial_spatial.json", "spatial_001.json", "spatial_002.json"],
)
def test_shipped_spatial_puzzles_are_valid(filename):
    path = Path(__file__).parent.parent / "data" / "puzzles" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    puzzle = SpatialPuzzle(data["puzzle_id"])
    puzzle.load(data)
    solution = [t["solution_rotation"] for t in data["tiles"]]
    assert puzzle.check_solution(solution)
