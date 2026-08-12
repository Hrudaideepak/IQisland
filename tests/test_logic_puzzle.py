"""Tests for puzzles.logic_puzzle.LogicPuzzle."""

import json
from pathlib import Path

import pytest

from puzzles.logic_puzzle import LogicPuzzle

DATA = {
    "grid_size": 2,
    "solution": [[1, 0], [0, 1]],
    "hints": ["h1"],
    "reward": {"energy": 10},
}


def test_load_and_init_state_gives_empty_grid():
    puzzle = LogicPuzzle("p1")
    puzzle.load(DATA)
    assert puzzle.get_user_init_state() == [[0, 0], [0, 0]]


def test_check_solution():
    puzzle = LogicPuzzle("p1")
    puzzle.load(DATA)
    assert puzzle.check_solution([[1, 0], [0, 1]])
    assert not puzzle.check_solution([[0, 0], [0, 0]])


def test_load_rejects_bad_grid_size():
    puzzle = LogicPuzzle("p1")
    with pytest.raises(ValueError):
        puzzle.load({"grid_size": 0, "solution": []})


def test_load_rejects_mismatched_solution_rows():
    puzzle = LogicPuzzle("p1")
    with pytest.raises(ValueError):
        puzzle.load({"grid_size": 2, "solution": [[1, 0]]})
    with pytest.raises(ValueError):
        puzzle.load({"grid_size": 2, "solution": [[1, 0], [1]]})


def test_default_reward():
    puzzle = LogicPuzzle("p1")
    puzzle.load({"grid_size": 1, "solution": [[1]]})
    assert puzzle.get_reward() == {"energy": 10}


@pytest.mark.parametrize("filename", ["tutorial_logic.json", "logic_001.json", "logic_002.json"])
def test_shipped_logic_puzzles_are_valid(filename):
    path = Path(__file__).parent.parent / "data" / "puzzles" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    puzzle = LogicPuzzle(data["puzzle_id"])
    puzzle.load(data)
    assert puzzle.check_solution(data["solution"])
    assert puzzle.get_reward()
