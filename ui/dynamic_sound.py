"""Adaptive audio: music layers that react to game state, plus SFX helper."""

from __future__ import annotations

from kivy.core.audio import SoundLoader

from core.constants import (
    CRITICAL_THRESHOLD,
    EVENT_GAME_OVER,
    EVENT_PUZZLE_SOLVED,
    EVENT_STATS_UPDATED,
)
from core.event_bus import EventBus

_MUSIC_DAY = "assets/sounds/music/day_theme.ogg"
_MUSIC_LOW_SANITY = "assets/sounds/music/low_sanity_layer.ogg"
_SFX_SUCCESS = "assets/sounds/music/puzzle_success.ogg"


class DynamicSound:
    """Plays looping ambience and adjusts it to the player's sanity.

    Attach to the shared event bus: updates itself on stat changes and plays
    a stinger when puzzles are solved. All volumes follow the app settings.
    """

    def __init__(self, event_bus: EventBus, settings, base_path: str = "") -> None:
        self._settings = settings
        self._base = base_path
        self._day = self._load(_MUSIC_DAY)
        self._low_sanity = self._load(_MUSIC_LOW_SANITY)
        self._subscribe(event_bus)

    # ------------------------------------------------------------------
    def _subscribe(self, event_bus: EventBus) -> None:
        event_bus.subscribe(EVENT_STATS_UPDATED, self._on_stats)
        event_bus.subscribe(EVENT_PUZZLE_SOLVED, self._on_puzzle_solved)
        event_bus.subscribe(EVENT_GAME_OVER, self._on_game_over)

    def _load(self, rel: str):
        sound = SoundLoader.load(self._base + rel)
        if sound is not None:
            sound.loop = True
        return sound

    def start(self) -> None:
        for snd in (self._day, self._low_sanity):
            if snd and snd.state != "play":
                self._set_vol(snd, 0.0)
                snd.play()

    def stop(self) -> None:
        for snd in (self._day, self._low_sanity):
            if snd:
                snd.stop()

    def _set_vol(self, snd, fraction: float) -> None:
        snd.volume = float(self._settings.get("music_volume", 1.0)) * fraction

    # ------------------------------------------------------------------
    def _on_stats(self, stats) -> None:
        if self._day is None:
            return
        sanity = stats.get("sanity", 100.0) if stats else 100.0
        # Low-sanity layer fades in as sanity drops below the critical band.
        layer = 0.0
        if self._low_sanity is not None and sanity < CRITICAL_THRESHOLD:
            layer = 1.0 - (sanity / CRITICAL_THRESHOLD)
        self._set_vol(self._day, 0.9)
        if self._low_sanity is not None:
            if layer > 0 and self._low_sanity.state != "play":
                self._low_sanity.play()
            self._set_vol(self._low_sanity, layer)
            if layer == 0 and self._low_sanity.state == "play":
                self._low_sanity.stop()

    def _on_puzzle_solved(self, _data) -> None:
        sfx = SoundLoader.load(self._base + _SFX_SUCCESS)
        if sfx is not None:
            sfx.volume = float(self._settings.get("sfx_volume", 1.0))
            sfx.play()

    def _on_game_over(self, _data) -> None:
        self.stop()
