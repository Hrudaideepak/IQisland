"""Tests for puzzles.word_puzzle.WordPuzzle."""

import json
from pathlib import Path

import pytest

from puzzles.word_puzzle import WordPuzzle

DATA = {
    "scrambled": "HACEB",
    "solutions": ["beach"],
    "hints": ["h1"],
    "reward": {"hunger": 15},
}


def test_init_state_is_scrambled_word():
    puzzle = WordPuzzle("w1")
    puzzle.load(DATA)
    assert puzzle.get_user_init_state() == "HACEB"


def test_check_solution_is_case_and_whitespace_insensitive():
    puzzle = WordPuzzle("w1")
    puzzle.load(DATA)
    assert puzzle.check_solution("beach")
    assert puzzle.check_solution("BEACH")
    assert puzzle.check_solution("  Beach  ")
    assert not puzzle.check_solution("beachs")


def test_multiple_solutions_accepted():
    puzzle = WordPuzzle("w1")
    puzzle.load({"scrambled": "ABC", "solutions": ["cab", "bac"]})
    assert puzzle.check_solution("cab")
    assert puzzle.check_solution("BAC")


def test_load_accepts_single_solution_string():
    puzzle = WordPuzzle("w1")
    puzzle.load({"scrambled": "ABC", "solutions": "cab"})
    assert puzzle.check_solution("cab")


def test_load_rejects_missing_fields():
    puzzle = WordPuzzle("w1")
    with pytest.raises(ValueError):
        puzzle.load({"scrambled": "", "solutions": ["x"]})
    with pytest.raises(ValueError):
        puzzle.load({"scrambled": "ABC", "solutions": []})


@pytest.mark.parametrize("filename", ["word_001.json", "word_002.json"])
def test_shipped_word_puzzles_are_valid(filename):
    path = Path(__file__).parent.parent / "data" / "puzzles" / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    puzzle = WordPuzzle(data["puzzle_id"])
    puzzle.load(data)
    assert all(puzzle.check_solution(s) for s in data["solutions"])
    # An anagram must be made of the same letters as its solution.
    for solution in data["solutions"]:
        assert sorted(data["scrambled"].lower()) == sorted(solution.lower())
