"""Interactive island map: one button per reachable location."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

from core.constants import EVENT_PLAYER_MOVED, EVENT_PUZZLE_SOLVED

_STATE_STYLE = {
    "current": {"text_prefix": "< ", "text_suffix": " >", "disabled": True},
    "travel": {"text_prefix": "", "text_suffix": "", "disabled": False},
    "locked": {"text_prefix": "[locked] ", "text_suffix": "", "disabled": True},
    "far": {"text_prefix": "", "text_suffix": "", "disabled": True},
}


class MapWidget(BoxLayout):
    """Lists island nodes and supports traveling between adjacent unlocked ones.

    The widget subscribes to game events so it re-renders whenever puzzles
    unlock new areas or the player moves.
    """

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("spacing", 6)
        kwargs.setdefault("padding", 8)
        super().__init__(**kwargs)
        self._subscribed = False
        self.refresh()

    # ------------------------------------------------------------------
    # Event wiring — attach/detach with the widget tree, not ad-hoc clocks.
    # ------------------------------------------------------------------
    def on_parent(self, _widget, parent) -> None:
        if parent is None:
            self._detach()
        else:
            self._attach()

    def _attach(self) -> None:
        if self._subscribed:
            return
        bus = getattr(App.get_running_app(), "event_bus", None)
        if bus is not None:
            bus.subscribe(EVENT_PLAYER_MOVED, self._on_game_event)
            bus.subscribe(EVENT_PUZZLE_SOLVED, self._on_game_event)
            self._subscribed = True

    def _detach(self) -> None:
        if not self._subscribed:
            return
        bus = getattr(App.get_running_app(), "event_bus", None)
        if bus is not None:
            bus.unsubscribe(EVENT_PLAYER_MOVED, self._on_game_event)
            bus.unsubscribe(EVENT_PUZZLE_SOLVED, self._on_game_event)
        self._subscribed = False

    def _on_game_event(self, _data) -> None:
        self.refresh()

    # ------------------------------------------------------------------
    def _node_state(self, manager, node_id: str) -> str:
        if node_id == manager.current_node_id:
            return "current"
        node = manager.island_map.get_node(node_id)
        if not node.unlocked:
            return "locked"
        current = manager.current_node_id
        if current is not None and node_id in manager.island_map.neighbors(current):
            return "travel"
        return "far"

    def refresh(self) -> None:
        """Rebuild the node list from the current game state."""
        self.clear_widgets()
        manager = getattr(App.get_running_app(), "game_manager", None)
        if manager is None or len(manager.island_map) == 0:
            self.add_widget(Label(text="No island data loaded."))
            return

        for node in manager.island_map:
            state = self._node_state(manager, node.node_id)
            style = _STATE_STYLE[state]
            label = f"{style['text_prefix']}{node.name}{style['text_suffix']}"
            if node.puzzle_id and node.puzzle_id in manager.solved_puzzle_ids:
                label += "  (solved)"
            btn = Button(text=label, disabled=style["disabled"])
            btn.bind(on_press=lambda _b, nid=node.node_id: self._travel(nid))
            self.add_widget(btn)

    def _travel(self, node_id: str) -> None:
        manager = App.get_running_app().game_manager
        try:
            manager.travel_to(node_id)
        except ValueError:
            # Stale UI state; just re-render — the map will correct itself.
            self.refresh()
