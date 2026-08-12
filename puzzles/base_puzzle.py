"""Abstract base class for all puzzle types."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BasePuzzle(ABC):
    """Common interface every puzzle implements.

    Subclasses load their definition from a data dict (usually decoded from
    one of the files under ``data/puzzles/``) and then answer questions about
    user progress, hints and rewards without mutating the source data.
    """

    def __init__(self, puzzle_id: str) -> None:
        if not puzzle_id:
            raise ValueError("puzzle_id must be a non-empty string")
        self.puzzle_id = puzzle_id
        self.data: dict[str, Any] | None = None
        self._hint_index = 0

    @property
    def is_loaded(self) -> bool:
        return self.data is not None

    def _require_loaded(self) -> dict[str, Any]:
        if self.data is None:
            raise RuntimeError(
                f"Puzzle {self.puzzle_id!r} has no data; call load() first"
            )
        return self.data

    @abstractmethod
    def load(self, data: dict[str, Any]) -> None:
        """Load puzzle data (e.g. decoded from JSON)."""

    @abstractmethod
    def get_user_init_state(self) -> Any:
        """Return the initial state for the user to start solving."""

    @abstractmethod
    def check_solution(self, user_input: Any) -> bool:
        """Check if the user's input solves the puzzle."""

    @abstractmethod
    def _hints(self) -> list[str]:
        """The full ordered hint list for this puzzle."""

    def get_hint(self) -> str:
        """Return the next hint without exhausting the shared data.

        Hints cycle by index instead of being popped, so ``self.data`` stays
        intact and the puzzle can be replayed or serialised at any time.
        """
        hints = self._hints()
        if not hints:
            return "No hints available for this puzzle."
        hint = hints[min(self._hint_index, len(hints) - 1)]
        self._hint_index += 1
        return hint

    def reset_hints(self) -> None:
        """Rewind hint progression back to the first hint."""
        self._hint_index = 0

    def get_reward(self) -> dict[str, Any]:
        """Return the reward for solving the puzzle."""
        data = self._require_loaded()
        return data.get("reward", {})

    def __repr__(self) -> str:
        state = "loaded" if self.is_loaded else "empty"
        return f"{type(self).__name__}(puzzle_id={self.puzzle_id!r}, {state})"
