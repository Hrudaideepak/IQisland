"""Tests for island.weather.WeatherSystem."""

import random

import pytest

from island.weather import WEATHER_EFFECTS, WeatherSystem, WeatherType


def test_initial_weather_and_effects():
    ws = WeatherSystem(WeatherType.RAIN)
    assert ws.current == WeatherType.RAIN
    assert ws.effects() == WEATHER_EFFECTS[WeatherType.RAIN]
    assert ws.effects()["energy"] > 1.0


def test_clear_weather_has_no_effects():
    ws = WeatherSystem(WeatherType.CLEAR)
    assert ws.effects() == {}


def test_update_before_interval_changes_nothing():
    ws = WeatherSystem(WeatherType.CLEAR, rng=random.Random(0))
    assert not ws.update(30.0, interval=60.0)
    assert ws.current == WeatherType.CLEAR


def test_update_rolls_after_interval():
    ws = WeatherSystem(WeatherType.CLEAR, rng=random.Random(0))
    ws.update(60.0, interval=60.0)  # triggers a roll
    # Result is a valid weather type whatever the roll chose.
    assert ws.current in set(WeatherType)


def test_transition_timer_resets():
    ws = WeatherSystem(WeatherType.CLEAR, rng=random.Random(0))
    ws.update(60.0, interval=60.0)  # roll 1, timer reset
    assert not ws.update(10.0, interval=60.0)  # not due yet


def test_transitions_are_gradual():
    # Over many rolls, a CLEAR -> STORM jump should never happen directly.
    rng = random.Random(1)
    ws = WeatherSystem(WeatherType.CLEAR, rng=rng)
    for _ in range(200):
        previous = ws.current
        ws.update(60.0, interval=60.0)
        if previous == WeatherType.CLEAR:
            assert ws.current in (WeatherType.CLEAR, WeatherType.CLOUDY)


def test_negative_delta_time_rejected():
    ws = WeatherSystem()
    with pytest.raises(ValueError):
        ws.update(-1.0)


def test_all_weather_types_have_effects_entry():
    assert set(WEATHER_EFFECTS) == set(WeatherType)
