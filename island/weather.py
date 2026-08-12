"""Weather simulation with gameplay effects on stat decay."""

from __future__ import annotations

import random
from enum import Enum
from typing import Optional


class WeatherType(Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    RAIN = "rain"
    STORM = "storm"


# Extra decay multipliers applied while a weather type is active.
# 1.0 means "no effect"; values > 1 drain the stat faster.
WEATHER_EFFECTS: dict[WeatherType, dict[str, float]] = {
    WeatherType.CLEAR: {},
    WeatherType.CLOUDY: {"sanity": 1.1},
    WeatherType.RAIN: {"energy": 1.25, "sanity": 1.1},
    WeatherType.STORM: {"energy": 1.5, "sanity": 1.5},
}

# Allowed transitions and their weights, so weather drifts gradually rather
# than jumping arbitrarily (e.g. clear -> storm directly).
_TRANSITIONS: dict[WeatherType, dict[WeatherType, float]] = {
    WeatherType.CLEAR: {WeatherType.CLEAR: 0.6, WeatherType.CLOUDY: 0.4},
    WeatherType.CLOUDY: {
        WeatherType.CLEAR: 0.3,
        WeatherType.CLOUDY: 0.4,
        WeatherType.RAIN: 0.3,
    },
    WeatherType.RAIN: {
        WeatherType.CLOUDY: 0.4,
        WeatherType.RAIN: 0.4,
        WeatherType.STORM: 0.2,
    },
    WeatherType.STORM: {WeatherType.RAIN: 0.6, WeatherType.CLOUDY: 0.4},
}


class WeatherSystem:
    """Tracks current weather and rolls gradual transitions over time.

    Pass a seeded :class:`random.Random` for deterministic behaviour in tests.
    """

    def __init__(
        self,
        initial: WeatherType = WeatherType.CLEAR,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.current = initial
        self._rng = rng if rng is not None else random.Random()
        self._elapsed = 0.0

    def effects(self) -> dict[str, float]:
        """Decay multipliers for the current weather (stat name -> factor)."""
        return dict(WEATHER_EFFECTS[self.current])

    def update(self, delta_time: float, interval: float = 60.0) -> bool:
        """Advance time; every ``interval`` seconds the weather may change.

        Returns True if the weather actually changed during this update.
        """
        if delta_time < 0:
            raise ValueError("delta_time must not be negative")
        self._elapsed += delta_time
        if self._elapsed < interval:
            return False
        self._elapsed = 0.0
        return self._roll_transition()

    def _roll_transition(self) -> bool:
        options = _TRANSITIONS[self.current]
        types = list(options)
        weights = list(options.values())
        new_weather = self._rng.choices(types, weights=weights, k=1)[0]
        changed = new_weather != self.current
        self.current = new_weather
        return changed
