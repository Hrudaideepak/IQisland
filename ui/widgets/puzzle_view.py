"""Interactive widgets for each puzzle type.

Every view exposes a common surface used by the puzzle screen:

* ``get_submission()`` -> the player's current answer (puzzle-native type)
* ``reset()`` -> back to the puzzle's initial user state

Views render from the puzzle's ``get_user_init_state()`` and never touch the
solution directly — checking stays in the puzzle/model layer.
"""

from __future__ import annotations

from typing import Any

from kivy.properties import ObjectProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from puzzles.base_puzzle import BasePuzzle
from puzzles.logic_puzzle import LogicPuzzle
from puzzles.memory_puzzle import MemoryPuzzle
from puzzles.spatial_puzzle import SpatialPuzzle
from puzzles.word_puzzle import WordPuzzle

_UNSET = object()


class PuzzleView(BoxLayout):
    """Base class for puzzle-type widgets."""

    def __init__(self, puzzle: BasePuzzle, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("spacing", 8)
        kwargs.setdefault("padding", 8)
        super().__init__(**kwargs)
        self._puzzle = puzzle

    def get_submission(self) -> Any:  # pragma: no cover - abstract guard
        raise NotImplementedError

    def reset(self) -> None:
        """Rebuild the interactive area from the initial state."""
        raise NotImplementedError


class LogicGridView(PuzzleView):
    """Toggle grid for :class:`LogicPuzzle`."""

    def __init__(self, puzzle: LogicPuzzle, **kwargs):
        super().__init__(puzzle, **kwargs)
        self._build()

    def _build(self) -> None:
        self.clear_widgets()
        grid_state = self._puzzle.get_user_init_state()
        size = self._puzzle.grid_size

        grid = GridLayout(cols=size, rows=size, spacing=4)
        self._cells: list[list[Button]] = []
        for r in range(size):
            row: list[Button] = []
            for c in range(size):
                cell = Button(text="", background_color=(0.9, 0.9, 0.85, 1))
                cell.bind(on_press=lambda b, rr=r, cc=c: self._toggle(rr, cc))
                row.append(cell)
                grid.add_widget(cell)
            self._cells.append(row)
        self._grid_state = grid_state
        self.add_widget(grid)

    def _toggle(self, r: int, c: int) -> None:
        self._grid_state[r][c] = 1 - self._grid_state[r][c]
        filled = self._grid_state[r][c] == 1
        cell = self._cells[r][c]
        cell.text = "X" if filled else ""
        cell.background_color = (0.35, 0.62, 0.9, 1) if filled else (0.9, 0.9, 0.85, 1)

    def get_submission(self) -> list[list[int]]:
        return [row[:] for row in self._grid_state]

    def reset(self) -> None:
        self._build()


class MemorySequenceView(PuzzleView):
    """Free-recall ordering for :class:`MemoryPuzzle`.

    The sequence is shown once; the player then rebuilds it from a shuffled
    palette of symbols by tapping them in order.
    """

    def __init__(self, puzzle: MemoryPuzzle, **kwargs):
        super().__init__(puzzle, **kwargs)
        self._palette: list[Any] = sorted(set(self._puzzle.sequence), key=str)
        self._entry: list[Any] = list(self._puzzle.get_user_init_state())
        self._build()

    def _build(self) -> None:
        self.clear_widgets()
        self._progress = Label(
            text=f"Recalled 0/{self._puzzle.sequence_length}", size_hint_y=0.2
        )
        self.add_widget(self._progress)

        palette = GridLayout(cols=min(4, len(self._palette)), spacing=6,
                             size_hint_y=0.5)
        for symbol in self._palette:
            btn = Button(text=str(symbol))
            btn.bind(on_press=lambda _b, s=symbol: self._push(s))
            palette.add_widget(btn)
        self.add_widget(palette)

        controls = BoxLayout(size_hint_y=0.15, spacing=6)
        back = Button(text="Undo")
        back.bind(on_press=lambda _b: self._pop())
        clear = Button(text="Clear")
        clear.bind(on_press=lambda _b: self.reset())
        controls.add_widget(back)
        controls.add_widget(clear)
        self.add_widget(controls)

    def _push(self, symbol: Any) -> None:
        if len(self._entry) < self._puzzle.sequence_length:
            self._entry.append(symbol)
            self._progress.text = (
                f"Recalled {len(self._entry)}/{self._puzzle.sequence_length}"
            )

    def _pop(self) -> None:
        if self._entry:
            self._entry.pop()
            self._progress.text = (
                f"Recalled {len(self._entry)}/{self._puzzle.sequence_length}"
            )

    def get_submission(self) -> list[Any]:
        return list(self._entry)

    def reset(self) -> None:
        self._entry = []
        self._build()


class SpatialRotationView(PuzzleView):
    """Tap-to-rotate tile grid for :class:`SpatialPuzzle`."""

    _ARROWS = {0: "↑", 90: "→", 180: "↓", 270: "←"}

    def __init__(self, puzzle: SpatialPuzzle, **kwargs):
        super().__init__(puzzle, **kwargs)
        self._build()

    def _build(self) -> None:
        self.clear_widgets()
        self._rotations = list(self._puzzle.get_user_init_state())
        grid = GridLayout(cols=self._puzzle.cols, rows=self._puzzle.rows,
                          spacing=4)
        self._buttons: list[Button] = []
        for i, tile in enumerate(self._puzzle.tiles):
            btn = Button()
            btn.bind(on_press=lambda _b, idx=i: self._rotate(idx))
            self._style(btn, tile["type"], self._rotations[i])
            self._buttons.append(btn)
            grid.add_widget(btn)
        self.add_widget(grid)

    def _style(self, btn: Button, tile_type: str, rotation: int) -> None:
        arrow = self._ARROWS.get(rotation % 360, "?")
        glyph = "═" if tile_type == "straight" else "∟"
        btn.text = f"{glyph} {arrow}"

    def _rotate(self, index: int) -> None:
        self._rotations[index] = (self._rotations[index] + 90) % 360
        self._style(self._buttons[index],
                    self._puzzle.tiles[index]["type"], self._rotations[index])

    def get_submission(self) -> list[int]:
        return list(self._rotations)

    def reset(self) -> None:
        self._build()


class WordInputView(PuzzleView):
    """Text entry for :class:`WordPuzzle`."""

    def __init__(self, puzzle: WordPuzzle, **kwargs):
        super().__init__(puzzle, **kwargs)
        self._build()

    def _build(self) -> None:
        self.clear_widgets()
        scrambled = self._puzzle.get_user_init_state()
        self.add_widget(
            Label(text=f"Unscramble:  {' '.join(scrambled.upper())}",
                  size_hint_y=0.4)
        )
        self._input = TextInput(multiline=False, size_hint_y=0.3,
                                hint_text="Your answer")
        self.add_widget(self._input)

    def get_submission(self) -> str:
        return self._input.text

    def reset(self) -> None:
        self._input.text = ""


_VIEW_BY_TYPE = {
    LogicPuzzle: LogicGridView,
    MemoryPuzzle: MemorySequenceView,
    SpatialPuzzle: SpatialRotationView,
    WordPuzzle: WordInputView,
}


def create_puzzle_view(puzzle: BasePuzzle) -> PuzzleView:
    """Instantiate the interactive view matching ``puzzle``'s type."""
    view_cls = _VIEW_BY_TYPE.get(type(puzzle))
    if view_cls is None:
        raise ValueError(f"No view registered for puzzle type {type(puzzle).__name__}")
    return view_cls(puzzle)
