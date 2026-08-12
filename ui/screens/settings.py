"""Settings screen: live-edits the app's Settings object and persists it."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch

SCREEN_MAIN_MENU = "main_menu"


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=20, spacing=14)
        root.add_widget(Label(text="Settings", bold=True, size_hint_y=0.15))

        self._music = self._volume_row(root, "Music Volume", "music_volume")
        self._sfx = self._volume_row(root, "SFX Volume", "sfx_volume")

        hints_row = BoxLayout(size_hint_y=0.15, spacing=10)
        hints_row.add_widget(Label(text="Hints Enabled"))
        self._hints = Switch(active=True)
        self._hints.bind(active=self._on_hints)
        hints_row.add_widget(self._hints)
        root.add_widget(hints_row)

        back = Button(text="Save & Back", size_hint_y=0.15)
        back.bind(on_press=self._save_and_back)
        root.add_widget(back)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        """Sync controls with the current settings each time we show up."""
        app = App.get_running_app()
        settings = getattr(app, "settings", None)
        if settings is None:
            return
        self._music.value = float(settings.get("music_volume", 0.8))
        self._sfx.value = float(settings.get("sfx_volume", 1.0))
        self._hints.active = bool(settings.get("hints_enabled", True))

    # ------------------------------------------------------------------
    def _volume_row(self, parent, label: str, key: str) -> Slider:
        row = BoxLayout(size_hint_y=0.15, spacing=10)
        row.add_widget(Label(text=label))
        slider = Slider(min=0.0, max=1.0, value=1.0)
        slider.bind(value=lambda _s, v, k=key: self._on_volume(k, v))
        row.add_widget(slider)
        parent.add_widget(row)
        return slider

    def _on_volume(self, key: str, value: float) -> None:
        app = App.get_running_app()
        settings = getattr(app, "settings", None)
        if settings is not None:
            settings.set(key, round(float(value), 2))

    def _on_hints(self, _switch, active: bool) -> None:
        app = App.get_running_app()
        settings = getattr(app, "settings", None)
        if settings is not None:
            settings.set("hints_enabled", bool(active))

    def _save_and_back(self, _instance) -> None:
        app = App.get_running_app()
        settings = getattr(app, "settings", None)
        path = getattr(app, "settings_path", None)
        if settings is not None and path is not None:
            settings.save(path)
        if self.manager is not None:
            self.manager.current = SCREEN_MAIN_MENU
