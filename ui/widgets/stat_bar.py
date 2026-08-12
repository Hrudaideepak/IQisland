"""A labeled progress bar for one survival stat."""

from kivy.properties import NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar

from core.constants import STAT_MAX


class StatBar(BoxLayout):
    """Compact ``[IconName | bar | value]`` row used in the HUD."""

    stat_name = StringProperty("stat")
    value = NumericProperty(STAT_MAX)

    def __init__(self, stat_name: str = "stat", icon_color=(1, 1, 1), **kwargs):
        kwargs.setdefault("orientation", "horizontal")
        kwargs.setdefault("spacing", 6)
        super().__init__(**kwargs)
        self.stat_name = stat_name

        self._label = Label(
            text=stat_name.capitalize(),
            size_hint_x=0.34,
            color=icon_color,
        )
        self._bar = ProgressBar(max=int(STAT_MAX), size_hint_x=0.5)
        self._value_label = Label(text=str(int(STAT_MAX)), size_hint_x=0.16)

        self.add_widget(self._label)
        self.add_widget(self._bar)
        self.add_widget(self._value_label)
        self._sync()

    def on_value(self, _instance, _value) -> None:
        self._sync()

    def _sync(self) -> None:
        clamped = max(0.0, min(float(STAT_MAX), float(self.value)))
        self._bar.value = clamped
        self._value_label.text = str(int(clamped))
