"""Tests for puzzles.memory_puzzle.MemoryPuzzle."""

import json
from pathlib import Path

import pytest

from puzzles.memory_puzzle import MemoryPuzzle

DATA = {
    "sequence": ["red", "blue", "red", "green"],
    "hints": ["h1"],
    "reward": {"sanity": 10},
}


def test_load_and_check():
    puzzle = MemoryPuzzle("m1")
    puzzle.load(DATA)
    assert puzzle.sequence_length == 4
    assert puzzle.check_solution(["red", "blue", "red", "green"])
    assert not puzzle.check_solution(["red", "blue"])
    assert not puzzle.check_solution(["red", "blue", "green", "red"])


def test_load_rejects_empty_sequence():
    puzzle = MemoryPuzzle("m1")
    with pytest.raises(ValueError):
        puzzle.load({"sequence": []})


def test_init_state_is_empty_buffer():
    puzzle = MemoryPuzzle("m1")
    puzzle.load(DATA)
    assert puzzle.get_user_init_state() == []


@pytest.mark.parametrize("filename", ["memory_001.json", "memory_002.json"])
def test_shipped_memory_puzzles_are_valid(filename):
    path = Path(__file__).parent.parent / "data" / "puzzles" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    puzzle = MemoryPuzzle(data["puzzle_id"])
    puzzle.load(data)
    assert puzzle.check_solution(data["sequence"])
