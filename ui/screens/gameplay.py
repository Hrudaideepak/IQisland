"""Main gameplay screen: survival HUD, island map, weather, game-over flow."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen

from core.constants import EVENT_GAME_OVER, EVENT_STATS_UPDATED, EVENT_WEATHER_CHANGED
from ui.widgets.map_widget import MapWidget
from ui.widgets.stat_bar import StatBar

_SCREEN_MAIN_MENU = "main_menu"
_SCREEN_PUZZLE = "puzzle"


class GameplayScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._subscribed = False

        root = BoxLayout(orientation="vertical", padding=8, spacing=8)

        # HUD with live stat bars
        self._stat_bars = {
            "hunger": StatBar("hunger", icon_color=(1.0, 0.72, 0.3, 1)),
            "energy": StatBar("energy", icon_color=(0.6, 1.0, 0.6, 1)),
            "sanity": StatBar("sanity", icon_color=(0.8, 0.7, 1.0, 1)),
        }
        hud = BoxLayout(orientation="vertical", size_hint=(1, 0.22), spacing=2)
        for bar in self._stat_bars.values():
            hud.add_widget(bar)
        root.add_widget(hud)

        self._weather_label = Label(text="Weather: clear", size_hint=(1, 0.06))
        root.add_widget(self._weather_label)

        # Island map takes the main area
        self._map = MapWidget(size_hint=(1, 0.58))
        root.add_widget(self._map)

        actions = BoxLayout(size_hint=(1, 0.08), spacing=8)
        puzzle_btn = Button(text="Solve Puzzle Here")
        puzzle_btn.bind(on_press=self._open_puzzle)
        menu_btn = Button(text="Main Menu")
        menu_btn.bind(on_press=self._to_menu)
        actions.add_widget(puzzle_btn)
        actions.add_widget(menu_btn)
        root.add_widget(actions)

        self.add_widget(root)

    # ------------------------------------------------------------------
    # Screen + event lifecycle: subscriptions live exactly while visible.
    # ------------------------------------------------------------------
    def on_pre_enter(self, *args):
        bus = getattr(App.get_running_app(), "event_bus", None)
        if bus is not None and not self._subscribed:
            bus.subscribe(EVENT_STATS_UPDATED, self._on_stats)
            bus.subscribe(EVENT_WEATHER_CHANGED, self._on_weather)
            bus.subscribe(EVENT_GAME_OVER, self._on_game_over)
            self._subscribed = True
        self._map.refresh()

    def on_pre_leave(self, *args):
        bus = getattr(App.get_running_app(), "event_bus", None)
        if bus is not None and self._subscribed:
            bus.unsubscribe(EVENT_STATS_UPDATED, self._on_stats)
            bus.unsubscribe(EVENT_WEATHER_CHANGED, self._on_weather)
            bus.unsubscribe(EVENT_GAME_OVER, self._on_game_over)
            self._subscribed = False

    # ------------------------------------------------------------------
    def _on_stats(self, stats) -> None:
        for name, value in stats.items():
            if name in self._stat_bars:
                self._stat_bars[name].value = value

    def _on_weather(self, weather_name) -> None:
        self._weather_label.text = f"Weather: {weather_name}"

    def _on_game_over(self, _stats) -> None:
        content = BoxLayout(orientation="vertical", spacing=10, padding=10)
        content.add_widget(Label(
            text="You didn't survive the island...\nSolved puzzles: "
                 f"{len(App.get_running_app().game_manager.solved_puzzle_ids)}"
        ))
        buttons = BoxLayout(size_hint_y=0.4, spacing=10)
        restart = Button(text="Try Again")
        menu = Button(text="Main Menu")
        buttons.add_widget(restart)
        buttons.add_widget(menu)
        content.add_widget(buttons)

        popup = Popup(title="Game Over", content=content,
                      size_hint=(0.8, 0.5), auto_dismiss=False)
        restart.bind(on_press=lambda _b: self._restart(popup))
        menu.bind(on_press=lambda _b: self._quit_to_menu(popup))
        popup.open()

    # ------------------------------------------------------------------
    def _restart(self, popup: Popup) -> None:
        popup.dismiss()
        manager = App.get_running_app().game_manager
        manager.reset()
        manager.start()
        self._map.refresh()

    def _quit_to_menu(self, popup: Popup) -> None:
        popup.dismiss()
        self._to_menu()

    def _open_puzzle(self, _instance) -> None:
        manager = App.get_running_app().game_manager
        if manager.current_node_id:
            node = manager.island_map.get_node(manager.current_node_id)
            if node.puzzle_id and node.puzzle_id not in manager.solved_puzzle_ids:
                if self.manager is not None:
                    self.manager.current = _SCREEN_PUZZLE
                return
        self._weather_label.text = "No unsolved puzzle at this location."

    def _to_menu(self, _instance=None) -> None:
        manager = App.get_running_app().game_manager
        manager.save()
        manager.pause()
        if self.manager is not None:
            self.manager.current = _SCREEN_MAIN_MENU
