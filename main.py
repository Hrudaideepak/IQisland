"""Application entry point for IQIsland."""

import sys
import traceback
from pathlib import Path

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager

from core.event_bus import EventBus
from core.game_manager import GameManager
from core.save_system import SaveSystem
from core.settings import Settings
from island.island_map import IslandMap
from puzzles.puzzle_loader import PuzzleLoader
from ui.dynamic_sound import DynamicSound
from ui.screens.gameplay import GameplayScreen
from ui.screens.main_menu import MainMenu
from ui.screens.puzzle_screen import PuzzleScreen
from ui.screens.settings import SettingsScreen
from utils.json_loader import load_json
from utils.logger import get_logger

SCREEN_MAIN_MENU = "main_menu"
SCREEN_GAMEPLAY = "gameplay"
SCREEN_PUZZLE = "puzzle"
SCREEN_SETTINGS = "settings"


class IQIslandApp(App):
    """Root Kivy application; wires the core game systems to the UI."""

    def _install_crash_handler(self, data_dir: Path) -> None:
        """Write uncaught exceptions to a crash log in the user data dir.

        On Android this is the app's internal storage, so support can ask
        users for ``crash.log`` when diagnosing hard failures.
        """
        crash_log = data_dir / "crash.log"
        logger = get_logger("crash")

        def handle(exc_type, exc_value, exc_tb) -> None:
            try:
                with crash_log.open("a", encoding="utf-8") as fh:
                    traceback.print_exception(exc_type, exc_value, exc_tb, file=fh)
            except OSError:
                pass  # never let the crash handler itself crash
            logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
            sys.__excepthook__(exc_type, exc_value, exc_tb)

        sys.excepthook = handle

    def build(self) -> ScreenManager:
        # User-writable state lives alongside the app (user_data_dir on
        # Android points at internal app storage).
        data_dir = Path(self.user_data_dir or ".")
        data_dir.mkdir(parents=True, exist_ok=True)
        self.settings_path = data_dir / "settings.json"
        self._install_crash_handler(data_dir)

        self.settings = Settings.load(self.settings_path)
        self.event_bus = EventBus()
        self.sound = DynamicSound(self.event_bus, self.settings)

        save_system = SaveSystem(data_dir / "saves")
        island_map = IslandMap.from_dict(load_json("data/location_data.json"))
        self.game_manager = GameManager(
            self.event_bus, island_map=island_map, save_system=save_system
        )
        self.puzzle_loader = PuzzleLoader()

        sm = ScreenManager()
        sm.add_widget(MainMenu(name=SCREEN_MAIN_MENU))
        sm.add_widget(GameplayScreen(name=SCREEN_GAMEPLAY))
        sm.add_widget(PuzzleScreen(name=SCREEN_PUZZLE))
        sm.add_widget(SettingsScreen(name=SCREEN_SETTINGS))
        return sm

    # ------------------------------------------------------------------
    # App lifecycle: keep saving honest and the game loop scoped to gameplay.
    # ------------------------------------------------------------------
    def on_start(self) -> None:
        self.sound.start()

    def on_pause(self) -> bool:
        # Android pause: persist and freeze the sim; True allows resume.
        self.game_manager.save()
        self.game_manager.pause()
        return True

    def on_resume(self) -> None:
        pass  # gameplay screen re-subscribes itself; user resumes via menu

    def on_stop(self) -> None:
        self.game_manager.save()
        self.game_manager.stop()
        self.sound.stop()


if __name__ == "__main__":
    IQIslandApp().run()
