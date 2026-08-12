"""Smoke tests for the Kivy UI layer.

These require a working Kivy Window provider (real display or Xvfb), because
Kivy widgets call ``EventLoop.ensure_window()`` on construction. On truly
headless machines the whole module skips; CI runs them under ``xvfb-run`` —
see ``.github/workflows/ci.yml``.
"""

import os

import pytest

os.environ.setdefault("KIVY_NO_ARGS", "1")

pytest.importorskip("kivy")


def _window_available() -> bool:
    """True only if Kivy can actually create a Window here."""
    try:
        from kivy.base import EventLoop

        EventLoop.ensure_window()
        return EventLoop.window is not None
    except (SystemExit, Exception):
        return False


pytestmark = pytest.mark.skipif(
    not _window_available(),
    reason="Kivy Window provider unavailable (headless; use xvfb-run)",
)

from kivy.uix.screenmanager import Screen  # noqa: E402

from core.event_bus import EventBus  # noqa: E402
from core.game_manager import GameManager  # noqa: E402
from core.settings import Settings  # noqa: E402
from island.island_map import IslandMap  # noqa: E402
from puzzles.puzzle_loader import PuzzleLoader  # noqa: E402
from ui.screens.gameplay import GameplayScreen  # noqa: E402
from ui.screens.main_menu import MainMenu  # noqa: E402
from ui.screens.puzzle_screen import PuzzleScreen  # noqa: E402
from ui.screens.settings import SettingsScreen  # noqa: E402
from ui.widgets.puzzle_view import create_puzzle_view  # noqa: E402
from ui.widgets.stat_bar import StatBar  # noqa: E402


class FakeApp:
    """Stand-in for the running App exposing the same attributes screens use."""

    def __init__(self, tmp_path):
        self.event_bus = EventBus()
        self.settings = Settings()
        island_map = IslandMap.from_dict({
            "nodes": [
                {"node_id": "camp", "name": "Camp", "unlocked": True},
                {"node_id": "jungle", "name": "Jungle", "unlocked": True,
                 "puzzle_id": "word_001"},
            ],
            "edges": [["camp", "jungle"]],
        })
        self.game_manager = GameManager(self.event_bus, island_map=island_map)
        self.puzzle_loader = PuzzleLoader()
        self.settings_path = tmp_path / "settings.json"


@pytest.fixture()
def app(monkeypatch, tmp_path):
    """Install FakeApp as the running Kivy app for the duration of a test."""
    from kivy.app import App as KivyApp

    fake = FakeApp(tmp_path)
    monkeypatch.setattr(KivyApp, "get_running_app", staticmethod(lambda: fake))
    return fake


class TestStatBar:
    def test_renders_initial_value(self):
        bar = StatBar("hunger")
        assert bar.value == 100.0

    def test_updates_and_clamps(self):
        bar = StatBar("hunger")
        bar.value = 42.0
        assert "42" in bar._value_label.text
        bar.value = 500.0
        assert bar._value_label.text == "100"  # clamped to max


class TestScreenConstruction:
    def test_all_screens_build(self):
        MainMenu(name="main_menu")
        GameplayScreen(name="gameplay")
        PuzzleScreen(name="puzzle")
        SettingsScreen(name="settings")

    def test_screens_are_screens(self):
        assert isinstance(MainMenu(name="m"), Screen)


class TestGameplayFlow:
    def test_hud_updates_on_stats_event(self, app):
        screen = GameplayScreen(name="gameplay")
        screen.on_pre_enter()
        app.event_bus.dispatch("STATS_UPDATED",
                               {"hunger": 55, "energy": 66, "sanity": 77})
        assert screen._stat_bars["hunger"].value == 55
        assert screen._stat_bars["sanity"].value == 77
        screen.on_pre_leave()

    def test_subscription_lifecycle_is_balanced(self, app):
        screen = GameplayScreen(name="gameplay")
        before = app.event_bus.listener_count("STATS_UPDATED")
        screen.on_pre_enter()
        assert app.event_bus.listener_count("STATS_UPDATED") == before + 1
        screen.on_pre_leave()
        assert app.event_bus.listener_count("STATS_UPDATED") == before


class TestPuzzleScreen:
    def test_shows_puzzle_for_current_node(self, app):
        app.game_manager.travel_to("jungle")
        screen = PuzzleScreen(name="puzzle")
        screen.on_pre_enter()
        assert screen._puzzle is not None
        assert screen._puzzle.puzzle_id == "word_001"
        assert not screen._submit_btn.disabled

    def test_empty_node_gives_friendly_state(self, app):
        screen = PuzzleScreen(name="puzzle")  # current node = camp, no puzzle
        screen.on_pre_enter()
        assert screen._puzzle is None
        assert screen._submit_btn.disabled

    def test_solving_applies_reward_and_disables_submit(self, app):
        app.game_manager.travel_to("jungle")
        screen = PuzzleScreen(name="puzzle")
        screen.on_pre_enter()
        screen._view.reset()
        screen._view._input.text = "beach"  # word_001 solution
        screen._submit(None)
        assert "Solved" in screen._feedback.text
        assert screen._submit_btn.disabled
        assert "word_001" in app.game_manager.solved_puzzle_ids

    def test_wrong_answer_resets_view(self, app):
        app.game_manager.travel_to("jungle")
        screen = PuzzleScreen(name="puzzle")
        screen.on_pre_enter()
        screen._view._input.text = "wrong"
        screen._submit(None)
        assert "try again" in screen._feedback.text
        assert screen._view._input.text == ""


class TestPuzzleViews:
    def test_logic_view_toggles_and_submits(self):
        puzzle = PuzzleLoader().load("tutorial_logic")
        view = create_puzzle_view(puzzle)
        assert view.get_submission() == [[0, 0], [0, 0]]
        view._toggle(0, 0)
        view._toggle(1, 1)
        assert puzzle.check_solution(view.get_submission())

    def test_spatial_view_rotation_matches_solution(self):
        puzzle = PuzzleLoader().load("tutorial_spatial")
        view = create_puzzle_view(puzzle)
        # starts at 0 and 180; solutions are 90/90 => rotate once and 3 times
        view._rotate(0)
        view._rotate(1)
        view._rotate(1)
        view._rotate(1)
        assert puzzle.check_solution(view.get_submission())

    def test_memory_view_respects_sequence_length(self):
        puzzle = PuzzleLoader().load("memory_001")
        view = create_puzzle_view(puzzle)
        for s in puzzle.sequence:
            view._push(s)
        extra = len(view.get_submission())  # pushing a 5th must not grow
        view._push("extra")
        assert len(view.get_submission()) == extra
        assert puzzle.check_solution(view.get_submission())

    def test_unknown_puzzle_type_raises(self):
        class Weird:
            pass

        with pytest.raises(ValueError):
            create_puzzle_view(Weird())


class TestSettingsScreen:
    def test_controls_reflect_settings(self, app):
        app.settings.set("music_volume", 0.25)
        screen = SettingsScreen(name="settings")
        screen.on_pre_enter()
        assert screen._music.value == pytest.approx(0.25)

    def test_save_persists_to_disk(self, app):
        screen = SettingsScreen(name="settings")
        screen.on_pre_enter()
        screen._sfx.value = 0.5
        screen._save_and_back(None)
        reloaded = Settings.load(app.settings_path)
        assert reloaded.get("sfx_volume") == pytest.approx(0.5)
