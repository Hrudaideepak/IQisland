"""Anagram word puzzle."""

from __future__ import annotations

from typing import Any

from puzzles.base_puzzle import BasePuzzle


class WordPuzzle(BasePuzzle):
    """The player unscrambles letters to find the target word(s).

    Data format::

        {
          "scrambled": "alnds",
          "solutions": ["lands"],
          "hints": ["Found on every island."],
          "reward": {"hunger": 20}
        }

    Multiple accepted solutions are supported; matching is case-insensitive
    and surrounding whitespace is ignored.
    """

    def __init__(self, puzzle_id: str) -> None:
        super().__init__(puzzle_id)
        self.scrambled = ""
        self.solutions: list[str] = []
        self.hints: list[str] = []

    def load(self, data: dict[str, Any]) -> None:
        self.data = data
        self.scrambled = str(data.get("scrambled", "")).strip()
        solutions = data.get("solutions") or []
        if isinstance(solutions, str):
            solutions = [solutions]
        self.solutions = [str(s).strip().lower() for s in solutions if str(s).strip()]
        if not self.scrambled or not self.solutions:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: needs 'scrambled' and 'solutions'"
            )
        self.hints = list(data.get("hints", []))
        self.reset_hints()

    def get_user_init_state(self) -> str:
        """The scrambled letters presented to the player."""
        self._require_loaded()
        return self.scrambled

    @staticmethod
    def _normalise(text: Any) -> str:
        return str(text).strip().lower()

    def check_solution(self, user_input: Any) -> bool:
        self._require_loaded()
        return self._normalise(user_input) in self.solutions

    def _hints(self) -> list[str]:
        return self.hints

    def get_reward(self) -> dict[str, Any]:
        data = self._require_loaded()
        return data.get("reward", {"hunger": 20})
