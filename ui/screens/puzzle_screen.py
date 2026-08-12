"""Full-screen puzzle interaction: view, submit, hints, result feedback."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen

from ui.widgets.puzzle_view import create_puzzle_view

SCREEN_GAMEPLAY = "gameplay"


class PuzzleScreen(Screen):
    """Hosts the interactive view for the puzzle at the current map node."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._puzzle = None
        self._view = None

        self._root = BoxLayout(orientation="vertical", padding=12, spacing=10)
        self._title = Label(text="Puzzle", size_hint_y=0.1, bold=True)
        self._feedback = Label(text="", size_hint_y=0.1)

        self._content = BoxLayout()  # puzzle view goes here

        controls = BoxLayout(size_hint_y=0.12, spacing=10)
        self._hint_btn = Button(text="Hint")
        self._hint_btn.bind(on_press=self._show_hint)
        self._submit_btn = Button(text="Submit")
        self._submit_btn.bind(on_press=self._submit)
        back_btn = Button(text="Back to Island")
        back_btn.bind(on_press=self._back)
        controls.add_widget(self._hint_btn)
        controls.add_widget(self._submit_btn)
        controls.add_widget(back_btn)

        self._root.add_widget(self._title)
        self._root.add_widget(self._feedback)
        self._root.add_widget(self._content)
        self._root.add_widget(controls)
        self.add_widget(self._root)

    # ------------------------------------------------------------------
    # Screen lifecycle
    # ------------------------------------------------------------------
    def on_pre_enter(self, *args):
        self._load_current_puzzle()

    # ------------------------------------------------------------------
    def _load_current_puzzle(self) -> None:
        """Load the puzzle attached to the player's current map node."""
        app = App.get_running_app()
        manager = getattr(app, "game_manager", None)
        loader = getattr(app, "puzzle_loader", None)

        self._puzzle = None
        if manager is not None and loader is not None and manager.current_node_id:
            node = manager.island_map.get_node(manager.current_node_id)
            if node.puzzle_id and node.puzzle_id not in manager.solved_puzzle_ids:
                self._puzzle = loader.load(node.puzzle_id)

        self._content.clear_widgets()
        self._view = None
        self._feedback.text = ""
        self._submit_btn.disabled = self._puzzle is None
        self._hint_btn.disabled = self._puzzle is None

        if self._puzzle is None or not self._puzzle.is_loaded:
            self._title.text = "Nothing to solve here"
            self._content.add_widget(
                Label(text="This place holds no unsolved puzzle.\n"
                           "Travel somewhere else on the island.")
            )
            return

        title = self._puzzle.data.get("title", self._puzzle.puzzle_id)
        self._title.text = title
        self._view = create_puzzle_view(self._puzzle)
        self._content.add_widget(self._view)

    # ------------------------------------------------------------------
    def _show_hint(self, _instance) -> None:
        if self._puzzle is not None:
            self._feedback.text = f"Hint: {self._puzzle.get_hint()}"

    def _submit(self, _instance) -> None:
        if self._puzzle is None or self._view is None:
            return
        manager = App.get_running_app().game_manager

        if self._puzzle.check_solution(self._view.get_submission()):
            applied = manager.apply_puzzle_reward(
                self._puzzle.puzzle_id, self._puzzle.get_reward()
            )
            parts = [f"{k} +{v}" for k, v in
                     {**applied["stats"], **applied["items"]}.items()]
            self._feedback.text = "Solved! Rewards: " + (", ".join(parts) or "none")
            self._submit_btn.disabled = True
        else:
            self._feedback.text = "Not quite — try again."
            self._view.reset()

    def _back(self, _instance) -> None:
        if self.manager is not None:
            self.manager.current = SCREEN_GAMEPLAY
