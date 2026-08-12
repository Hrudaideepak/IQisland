"""Factory for constructing puzzles by type name."""

from __future__ import annotations

from typing import Any, Type

from puzzles.base_puzzle import BasePuzzle
from puzzles.logic_puzzle import LogicPuzzle
from puzzles.memory_puzzle import MemoryPuzzle
from puzzles.spatial_puzzle import SpatialPuzzle
from puzzles.word_puzzle import WordPuzzle

_REGISTRY: dict[str, Type[BasePuzzle]] = {
    "logic": LogicPuzzle,
    "memory": MemoryPuzzle,
    "spatial": SpatialPuzzle,
    "word": WordPuzzle,
}


class PuzzleFactory:
    """Creates puzzle instances, optionally loading their data at once."""

    @staticmethod
    def available_types() -> tuple[str, ...]:
        return tuple(sorted(_REGISTRY))

    @staticmethod
    def create_puzzle(puzzle_type: str, puzzle_id: str) -> BasePuzzle:
        """Instantiate a puzzle of ``puzzle_type``.

        Raises:
            ValueError: for unknown puzzle types, listing valid options.
        """
        puzzle_cls = _REGISTRY.get(puzzle_type)
        if puzzle_cls is None:
            known = ", ".join(PuzzleFactory.available_types())
            raise ValueError(
                f"Unknown puzzle type: {puzzle_type!r}. Available: {known}"
            )
        return puzzle_cls(puzzle_id)

    @staticmethod
    def create_and_load(
        puzzle_type: str, puzzle_id: str, data: dict[str, Any]
    ) -> BasePuzzle:
        """Instantiate a puzzle and load its data in one call."""
        puzzle = PuzzleFactory.create_puzzle(puzzle_type, puzzle_id)
        puzzle.load(data)
        return puzzle
