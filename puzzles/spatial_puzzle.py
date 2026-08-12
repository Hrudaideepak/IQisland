"""Pipe-rotation spatial puzzle."""

from __future__ import annotations

from typing import Any

from puzzles.base_puzzle import BasePuzzle


class SpatialPuzzle(BasePuzzle):
    """The player rotates tiles until every tile's orientation is correct.

    Data format::

        {
          "rows": 2,
          "cols": 2,
          "tiles": [
            {"type": "straight", "solution_rotation": 90, "start_rotation": 0},
            ...
          ],
          "hints": ["..."],
          "reward": {"energy": 15}
        }

    ``tiles`` is row-major and must contain exactly ``rows * cols`` entries.
    Rotations are degrees clockwise; solutions match modulo 360.
    """

    def __init__(self, puzzle_id: str) -> None:
        super().__init__(puzzle_id)
        self.rows = 0
        self.cols = 0
        self.tiles: list[dict[str, Any]] = []
        self.hints: list[str] = []

    def load(self, data: dict[str, Any]) -> None:
        self.data = data
        self.rows = int(data.get("rows", 0))
        self.cols = int(data.get("cols", 0))
        if self.rows <= 0 or self.cols <= 0:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: rows and cols must be positive"
            )
        self.tiles = [dict(tile) for tile in data.get("tiles", [])]
        if len(self.tiles) != self.rows * self.cols:
            raise ValueError(
                f"Puzzle {self.puzzle_id!r}: expected {self.rows * self.cols} "
                f"tiles, got {len(self.tiles)}"
            )
        for tile in self.tiles:
            tile.setdefault("start_rotation", 0)
            if "solution_rotation" not in tile:
                raise ValueError(
                    f"Puzzle {self.puzzle_id!r}: tile missing 'solution_rotation'"
                )
        self.hints = list(data.get("hints", []))
        self.reset_hints()

    def get_user_init_state(self) -> list[int]:
        """Current rotation of every tile, in its scrambled starting state."""
        self._require_loaded()
        return [tile["start_rotation"] for tile in self.tiles]

    def check_solution(self, user_input: list[int]) -> bool:
        """True when every tile rotation matches its solution (mod 360)."""
        self._require_loaded()
        if not isinstance(user_input, (list, tuple)) or len(user_input) != len(self.tiles):
            return False
        return all(
            int(rotation) % 360 == int(tile["solution_rotation"]) % 360
            for rotation, tile in zip(user_input, self.tiles)
        )

    def _hints(self) -> list[str]:
        return self.hints

    def get_reward(self) -> dict[str, Any]:
        data = self._require_loaded()
        return data.get("reward", {"energy": 15})
