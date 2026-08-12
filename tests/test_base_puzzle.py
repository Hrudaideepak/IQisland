"""Tests for the shared BasePuzzle behaviour (via concrete subclasses)."""

import pytest

from puzzles.base_puzzle import BasePuzzle
from puzzles.logic_puzzle import LogicPuzzle

LOGIC_DATA = {
    "grid_size": 2,
    "solution": [[1, 0], [0, 1]],
    "hints": ["hint one", "hint two"],
    "reward": {"energy": 10},
}


def test_cannot_instantiate_abstract_base():
    with pytest.raises(TypeError):
        BasePuzzle("x")


def test_puzzle_id_must_be_non_empty():
    with pytest.raises(ValueError):
        LogicPuzzle("")


def test_methods_require_loaded_data():
    puzzle = LogicPuzzle("p1")
    with pytest.raises(RuntimeError):
        puzzle.get_user_init_state()
    with pytest.raises(RuntimeError):
        puzzle.check_solution([])
    with pytest.raises(RuntimeError):
        puzzle.get_reward()


def test_repr_shows_load_state():
    puzzle = LogicPuzzle("p1")
    assert "empty" in repr(puzzle)
    puzzle.load(LOGIC_DATA)
    assert "loaded" in repr(puzzle)


def test_hints_are_non_destructive_and_repeat_last():
    puzzle = LogicPuzzle("p1")
    puzzle.load(LOGIC_DATA)
    assert puzzle.get_hint() == "hint one"
    assert puzzle.get_hint() == "hint two"
    assert puzzle.get_hint() == "hint two"  # stays on last hint
    # Source data is untouched so the puzzle can be replayed.
    assert puzzle.data["hints"] == ["hint one", "hint two"]


def test_reset_hints_rewinds_to_first():
    puzzle = LogicPuzzle("p1")
    puzzle.load(LOGIC_DATA)
    puzzle.get_hint()
    puzzle.reset_hints()
    assert puzzle.get_hint() == "hint one"


def test_empty_hint_list_gives_friendly_message():
    puzzle = LogicPuzzle("p1")
    data = dict(LOGIC_DATA, hints=[])
    puzzle.load(data)
    assert puzzle.get_hint() == "No hints available for this puzzle."
