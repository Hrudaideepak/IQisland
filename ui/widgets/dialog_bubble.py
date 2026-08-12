"""A rounded dialog bubble for narrator / NPC lines."""

from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label


class DialogBubble(BoxLayout):
    """Horizontal bubble containing a speaker name and their line."""

    speaker = StringProperty("")
    text = StringProperty("")

    def __init__(self, speaker: str = "", text: str = "", **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", 10)
        kwargs.setdefault("spacing", 4)
        super().__init__(**kwargs)
        self.speaker = speaker
        self.text = text

        self._speaker_label = Label(
            text=speaker, bold=True, size_hint_y=0.3, halign="left"
        )
        self._speaker_label.bind(size=self._speaker_label.setter("text_size"))
        self._text_label = Label(text=text, size_hint_y=0.7, halign="left",
                                 valign="top")
        self._text_label.bind(size=self._text_label.setter("text_size"))

        self.add_widget(self._speaker_label)
        self.add_widget(self._text_label)

    def on_speaker(self, _instance, value) -> None:
        self._speaker_label.text = value

    def on_text(self, _instance, value) -> None:
        self._text_label.text = value
