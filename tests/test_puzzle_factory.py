"""Tests for puzzles.puzzle_factory.PuzzleFactory."""

import pytest

from puzzles.logic_puzzle import LogicPuzzle
from puzzles.memory_puzzle import MemoryPuzzle
from puzzles.puzzle_factory import PuzzleFactory
from puzzles.spatial_puzzle import SpatialPuzzle
from puzzles.word_puzzle import WordPuzzle


@pytest.mark.parametrize(
    "puzzle_type,expected_cls",
    [
        ("logic", LogicPuzzle),
        ("memory", MemoryPuzzle),
        ("spatial", SpatialPuzzle),
        ("word", WordPuzzle),
    ],
)
def test_creates_each_registered_type(puzzle_type, expected_cls):
    puzzle = PuzzleFactory.create_puzzle(puzzle_type, "id1")
    assert isinstance(puzzle, expected_cls)
    assert puzzle.puzzle_id == "id1"


def test_unknown_type_error_lists_available_types():
    with pytest.raises(ValueError, match="logic"):
        PuzzleFactory.create_puzzle("quantum", "id1")


def test_available_types_is_sorted():
    types = PuzzleFactory.available_types()
    assert list(types) == sorted(types)
    assert set(types) == {"logic", "memory", "spatial", "word"}


def test_create_and_load():
    puzzle = PuzzleFactory.create_and_load(
        "word", "w1", {"scrambled": "HACEB", "solutions": ["beach"]}
    )
    assert puzzle.is_loaded
    assert puzzle.check_solution("beach")
