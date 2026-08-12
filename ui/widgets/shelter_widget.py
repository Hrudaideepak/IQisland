"""Shelter display + upgrade widget for the beach camp."""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label

_LEVEL_COST = {2: {"wood": 10, "stone": 5}}
_MAX_LEVEL = 2


class ShelterWidget(BoxLayout):
    """Shows the shelter level and lets the player upgrade it with resources."""

    def __init__(self, level: int = 1, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("spacing", 6)
        super().__init__(**kwargs)
        self.level = level

        self._image = Image(source=self._sprite_for(level), size_hint_y=0.6)
        self._label = Label(text=self._label_for(level), size_hint_y=0.2)
        self._upgrade_btn = Button(text=self._upgrade_text(), size_hint_y=0.2)
        self._upgrade_btn.bind(on_press=self._upgrade)

        self.add_widget(self._image)
        self.add_widget(self._label)
        self.add_widget(self._upgrade_btn)

    # ------------------------------------------------------------------
    @staticmethod
    def _sprite_for(level: int) -> str:
        return f"assets/images/environment/shelter_lv{min(level, _MAX_LEVEL)}.png"

    @staticmethod
    def _label_for(level: int) -> str:
        return "Driftwood Shelter" if level == 1 else "Stone Lodge"

    def _upgrade_text(self) -> str:
        if self.level >= _MAX_LEVEL:
            return "Fully upgraded"
        cost = _LEVEL_COST[self.level + 1]
        parts = ", ".join(f"{v} {k}" for k, v in cost.items())
        return f"Upgrade ({parts})"

    def _upgrade(self, _instance) -> None:
        if self.level >= _MAX_LEVEL:
            return
        manager = getattr(App.get_running_app(), "game_manager", None)
        if manager is None:
            return
        cost = _LEVEL_COST[self.level + 1]
        if not all(manager.inventory.has(k, v) for k, v in cost.items()):
            self._label.text = "Not enough resources!"
            return
        for item, amount in cost.items():
            manager.inventory.remove(item, amount)
        self.level += 1
        manager.save()

        self._image.source = self._sprite_for(self.level)
        self._image.reload()
        self._label.text = self._label_for(self.level)
        self._upgrade_btn.text = self._upgrade_text()
        self._upgrade_btn.disabled = self.level >= _MAX_LEVEL
