"""Load puzzle definitions from ``data/puzzles/*.json``."""

from __future__ import annotations

from pathlib import Path

from puzzles.base_puzzle import BasePuzzle
from puzzles.puzzle_factory import PuzzleFactory
from utils.json_loader import load_json

DEFAULT_PUZZLE_DIR = Path(__file__).resolve().parent.parent / "data" / "puzzles"


class PuzzleLoader:
    """Finds, parses and instantiates puzzles by id.

    Loaded puzzles are cached by id so repeated visits to a map node do not
    re-read the file. JSON is re-validated through each puzzle type's
    ``load()`` on first load only.
    """

    def __init__(self, puzzle_dir: Path | str = DEFAULT_PUZZLE_DIR) -> None:
        self.puzzle_dir = Path(puzzle_dir)
        self._cache: dict[str, BasePuzzle] = {}

    def load(self, puzzle_id: str) -> BasePuzzle:
        """Return the loaded puzzle instance for ``puzzle_id``.

        Raises:
            FileNotFoundError: if no ``<puzzle_id>.json`` exists.
            ValueError: if the JSON is invalid or fails schema validation.
        """
        if puzzle_id in self._cache:
            return self._cache[puzzle_id]

        data = load_json(self.puzzle_dir / f"{puzzle_id}.json")
        puzzle_type = data.get("type")
        if not puzzle_type:
            raise ValueError(f"Puzzle {puzzle_id!r} data is missing 'type'")
        if data.get("puzzle_id", puzzle_id) != puzzle_id:
            raise ValueError(
                f"Puzzle file id mismatch: expected {puzzle_id!r}, "
                f"file declares {data['puzzle_id']!r}"
            )
        puzzle = PuzzleFactory.create_and_load(puzzle_type, puzzle_id, data)
        self._cache[puzzle_id] = puzzle
        return puzzle

    def clear_cache(self) -> None:
        self._cache.clear()
