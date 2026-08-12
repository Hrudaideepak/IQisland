"""Main menu screen with continue/start/settings."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.screenmanager import Screen

SCREEN_GAMEPLAY = "gameplay"
SCREEN_SETTINGS = "settings"


class MainMenu(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=50, spacing=20)

        layout.add_widget(Image(source="assets/images/ui/logo.png",
                                size_hint=(1, 0.4), allow_stretch=True))

        self._btn_continue = Button(text="Continue", size_hint=(1, 0.15))
        self._btn_continue.bind(on_press=self.continue_game)
        layout.add_widget(self._btn_continue)

        btn_start = Button(text="New Game", size_hint=(1, 0.15))
        btn_start.bind(on_press=self.start_game)
        layout.add_widget(btn_start)

        btn_settings = Button(text="Settings", size_hint=(1, 0.15))
        btn_settings.bind(on_press=self.open_settings)
        layout.add_widget(btn_settings)

        self.add_widget(layout)

    def on_pre_enter(self, *args):
        """'Continue' is only meaningful when a save actually exists."""
        app = App.get_running_app()
        manager = getattr(app, "game_manager", None)
        has_save = (
            manager is not None
            and manager.save_system is not None
            and manager.save_system.exists(manager.save_slot)
        )
        self._btn_continue.disabled = not has_save

    # ------------------------------------------------------------------
    def continue_game(self, _instance) -> None:
        app = App.get_running_app()
        manager = app.game_manager
        if manager.load():
            manager.reset_clock_flags()
            manager.start()
            self._goto_gameplay()

    def start_game(self, _instance) -> None:
        app = App.get_running_app()
        manager = app.game_manager
        manager.reset()
        manager.start()
        self._goto_gameplay()

    def open_settings(self, _instance) -> None:
        if self.manager is not None:
            self.manager.current = SCREEN_SETTINGS

    def _goto_gameplay(self) -> None:
        if self.manager is not None:
            self.manager.current = SCREEN_GAMEPLAY
