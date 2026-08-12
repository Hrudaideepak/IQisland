"""Sequence-recall memory puzzle."""

from __future__ import annotations

from typing import Any

from puzzles.base_puzzle import BasePuzzle


class MemoryPuzzle(BasePuzzle):
    """The player watches a sequence of symbols, then repeats it.

    Data format::

        {
          "sequence": ["red", "blue", "red", "green"],
          "hints": ["It starts with red..."],
          "reward": {"sanity": 5}
        }
    """

    def __init__(self, puzzle_id: str) -> None:
        super().__init__(puzzle_id)
        self.sequence: list[Any] = []
        self.hints: list[str] = []

    def load(self, data: dict[str, Any]) -> None:
        self.data = data
        self.sequence = list(data.get("sequence", []))
        if not self.sequence:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: sequence must be non-empty"
            )
        self.hints = list(data.get("hints", []))
        self.reset_hints()

    def get_user_init_state(self) -> list[Any]:
        """An empty recall buffer the player fills in."""
        self._require_loaded()
        return []

    @property
    def sequence_length(self) -> int:
        return len(self.sequence)

    def check_solution(self, user_input: list[Any]) -> bool:
        self._require_loaded()
        return list(user_input) == self.sequence

    def _hints(self) -> list[str]:
        return self.hints

    def get_reward(self) -> dict[str, Any]:
        data = self._require_loaded()
        return data.get("reward", {"sanity": 5})
