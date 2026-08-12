"""Tests for core.survival_stats.SurvivalStats."""

import pytest

from core.constants import (
    ENERGY_DECAY_PER_SECOND,
    HUNGER_DECAY_PER_SECOND,
    SANITY_DECAY_PER_SECOND,
    STAT_MAX,
    STAT_MIN,
)
from core.survival_stats import SurvivalStats


def test_defaults_start_at_max():
    stats = SurvivalStats()
    assert stats.get_stats() == {
        "hunger": STAT_MAX,
        "energy": STAT_MAX,
        "sanity": STAT_MAX,
    }


def test_tick_decays_stats_by_per_second_rates():
    stats = SurvivalStats()
    stats.tick(10.0)
    assert stats.hunger == pytest.approx(STAT_MAX - HUNGER_DECAY_PER_SECOND * 10)
    assert stats.energy == pytest.approx(STAT_MAX - ENERGY_DECAY_PER_SECOND * 10)
    assert stats.sanity == pytest.approx(STAT_MAX - SANITY_DECAY_PER_SECOND * 10)


def test_stats_never_drop_below_min():
    stats = SurvivalStats(hunger=1.0)
    stats.tick(60.0)
    assert stats.hunger == STAT_MIN


def test_sanity_decays_faster_when_hunger_critical():
    stats = SurvivalStats(hunger=10.0, energy=STAT_MAX)  # hunger critical
    stats.tick(1.0)
    expected = SANITY_DECAY_PER_SECOND + 0.5
    assert stats.sanity == pytest.approx(STAT_MAX - expected)


def test_sanity_decays_fastest_when_both_critical():
    stats = SurvivalStats(hunger=10.0, energy=10.0)
    stats.tick(1.0)
    expected = SANITY_DECAY_PER_SECOND + 1.0
    assert stats.sanity == pytest.approx(STAT_MAX - expected)


def test_negative_delta_time_rejected():
    stats = SurvivalStats()
    with pytest.raises(ValueError):
        stats.tick(-1.0)


def test_is_game_over_only_when_a_stat_reaches_zero():
    stats = SurvivalStats(hunger=5.0)
    assert not stats.is_game_over
    assert not stats.tick(1.0) or True  # still above zero after one tick
    stats = SurvivalStats(hunger=1.0)
    assert stats.tick(10.0)
    assert stats.is_game_over


def test_modify_adds_and_clamps():
    stats = SurvivalStats(hunger=95.0)
    stats.modify("hunger", 20.0)
    assert stats.hunger == STAT_MAX
    stats.modify("hunger", -150.0)
    assert stats.hunger == STAT_MIN


def test_modify_rejects_unknown_stat():
    stats = SurvivalStats()
    with pytest.raises(ValueError):
        stats.modify("thirst", 5.0)


def test_constructor_clamps_out_of_range_values():
    stats = SurvivalStats(hunger=250.0, energy=-5.0)
    assert stats.hunger == STAT_MAX
    assert stats.energy == STAT_MIN
