"""Grid-based logic puzzle (e.g. nonogram-style fill patterns)."""

from __future__ import annotations

from typing import Any

from puzzles.base_puzzle import BasePuzzle


class LogicPuzzle(BasePuzzle):
    """The player fills an N×N grid to match a hidden binary solution."""

    def __init__(self, puzzle_id: str) -> None:
        super().__init__(puzzle_id)
        self.grid_size = 0
        self.solution: list[list[int]] = []
        self.hints: list[str] = []

    def load(self, data: dict[str, Any]) -> None:
        self.data = data
        self.grid_size = int(data.get("grid_size", 0))
        if self.grid_size <= 0:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: grid_size must be a positive int"
            )
        self.solution = data.get("solution", [])
        self._validate_solution()
        self.hints = list(data.get("hints", []))
        self.reset_hints()

    def _validate_solution(self) -> None:
        if len(self.solution) != self.grid_size:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: solution has {len(self.solution)} "
                f"rows, expected {self.grid_size}"
            )
        for row in self.solution:
            if len(row) != self.grid_size:
                raise ValueError(
                    f"Puzzle {self.puzzle_id!r}: solution rows must all have "
                    f"{self.grid_size} cells"
                )

    def get_user_init_state(self) -> list[list[int]]:
        """An empty (all-zero) grid of the correct size."""
        self._require_loaded()
        return [[0] * self.grid_size for _ in range(self.grid_size)]

    def check_solution(self, user_input: list[list[int]]) -> bool:
        self._require_loaded()
        return user_input == self.solution

    def _hints(self) -> list[str]:
        return self.hints

    def get_reward(self) -> dict[str, Any]:
        data = self._require_loaded()
        return data.get("reward", {"energy": 10})
