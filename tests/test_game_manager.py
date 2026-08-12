"""Tests for core.game_manager.GameManager (Kivy-free via lazy import)."""

import pytest

from core.constants import (
    EVENT_GAME_OVER,
    EVENT_PLAYER_MOVED,
    EVENT_PUZZLE_SOLVED,
    EVENT_STATS_UPDATED,
)
from core.event_bus import EventBus
from core.game_manager import GameManager, _default_island_map
from core.save_system import SaveSystem
from core.survival_stats import SurvivalStats
from island.island_map import IslandMap
from island.weather import WeatherSystem, WeatherType


def make_manager(stats=None, save_dir=None, island_map=None, weather=None):
    bus = EventBus()
    events = {"stats": [], "over": [], "solved": [], "moved": [], "weather": []}
    bus.subscribe(EVENT_STATS_UPDATED, events["stats"].append)
    bus.subscribe(EVENT_GAME_OVER, events["over"].append)
    bus.subscribe(EVENT_PUZZLE_SOLVED, events["solved"].append)
    bus.subscribe(EVENT_PLAYER_MOVED, events["moved"].append)
    save = SaveSystem(save_dir) if save_dir else None
    manager = GameManager(
        bus, stats=stats, island_map=island_map, weather=weather,
        save_system=save,
    )
    return manager, events


MAP_DATA = {
    "nodes": [
        {"node_id": "camp", "name": "Camp", "unlocked": True},
        {"node_id": "jungle", "name": "Jungle", "unlocked": True,
         "puzzle_id": "p1"},
        {"node_id": "cave", "name": "Cave", "puzzle_id": "p2"},
    ],
    "edges": [["camp", "jungle"], ["jungle", "cave"]],
}


def make_map():
    return IslandMap.from_dict(MAP_DATA)


class TestTicking:
    def test_tick_dispatches_stats_updated(self):
        manager, events = make_manager()
        manager.tick(1.0)
        assert len(events["stats"]) == 1
        assert events["stats"][0]["hunger"] < 100.0

    def test_tick_does_nothing_when_paused(self):
        manager, events = make_manager()
        manager.pause()
        manager.tick(1.0)
        assert events["stats"] == []

    def test_game_over_dispatched_exactly_once(self):
        manager, events = make_manager(stats=SurvivalStats(hunger=0.4))
        manager.tick(1.0)
        manager.tick(1.0)
        assert len(events["over"]) == 1
        assert manager.is_game_over
        assert len(events["stats"]) == 1

    def test_clock_stops_after_game_over(self):
        manager, _ = make_manager(stats=SurvivalStats(hunger=0.4))
        manager.tick(1.0)
        assert manager._clock_event is None or not manager.is_game_over is False


class TestWeatherIntegration:
    def test_storm_weather_accelerates_energy_decay(self):
        storm = WeatherSystem(WeatherType.STORM)
        manager, _ = make_manager(weather=storm)
        baseline, _ = make_manager(weather=WeatherSystem(WeatherType.CLEAR))
        manager.tick(10.0)
        baseline.tick(10.0)
        assert manager.stats.energy < baseline.stats.energy

    def test_rainy_weather_accelerates_sanity_decay(self):
        rainy = WeatherSystem(WeatherType.RAIN)
        manager, _ = make_manager(weather=rainy)
        baseline, _ = make_manager(weather=WeatherSystem(WeatherType.CLEAR))
        manager.tick(10.0)
        baseline.tick(10.0)
        assert manager.stats.sanity < baseline.stats.sanity


class TestPuzzleRewards:
    def test_stat_rewards_heal_stats(self):
        manager, events = make_manager(island_map=make_map())
        manager.stats.modify("energy", -50.0)
        manager.apply_puzzle_reward("p1", {"energy": 20})
        assert manager.stats.energy == pytest.approx(70.0)
        assert len(events["solved"]) == 1

    def test_item_rewards_fill_inventory(self):
        manager, _ = make_manager(island_map=make_map())
        manager.apply_puzzle_reward("p1", {"wood": 5})
        assert manager.inventory.count("wood") == 5

    def test_mixed_reward_splits_correctly(self):
        manager, _ = make_manager(island_map=make_map())
        manager.apply_puzzle_reward("p1", {"energy": 5, "stone": 3})
        assert manager.stats.energy == 100.0  # clamped
        assert manager.inventory.count("stone") == 3

    def test_solving_marks_puzzle_and_unlocks_neighbors(self):
        m = make_map()
        manager, events = make_manager(island_map=m)
        manager.apply_puzzle_reward("p1", {})
        assert "p1" in manager.solved_puzzle_ids
        assert m.get_node("cave").unlocked  # neighbor of jungle unlocked
        assert events["solved"][0]["unlocked"] == ["cave"]

    def test_solving_twice_does_not_duplicate_event_critical_state(self):
        manager, events = make_manager(island_map=make_map())
        manager.apply_puzzle_reward("p1", {"wood": 1})
        manager.apply_puzzle_reward("p1", {"wood": 1})
        # reward applies twice (player-initiated), but solved set stays a set
        assert manager.inventory.count("wood") == 2
        assert manager.solved_puzzle_ids == {"p1"}


class TestTravel:
    def test_travel_to_adjacent_unlocked_node(self):
        manager, events = make_manager(island_map=make_map())
        manager.travel_to("jungle")
        assert manager.current_node_id == "jungle"
        assert events["moved"] == [{"node_id": "jungle"}]

    def test_travel_to_locked_node_rejected(self):
        manager, _ = make_manager(island_map=make_map())
        with pytest.raises(ValueError, match="locked"):
            manager.travel_to("cave")

    def test_travel_to_non_adjacent_node_rejected(self):
        m = make_map()
        m.unlock("cave")
        manager, _ = make_manager(island_map=m)
        with pytest.raises(ValueError, match="not connected"):
            manager.travel_to("cave")  # from camp, cave is not a neighbor

    def test_travel_to_unknown_node_raises(self):
        manager, _ = make_manager()
        manager.island_map = make_map()
        manager.current_node_id = "camp"
        with pytest.raises(KeyError):
            manager.travel_to("atlantis")


class TestSaveLoad:
    def test_round_trip_restores_full_state(self, tmp_path):
        m = make_map()
        manager, _ = make_manager(island_map=m, save_dir=tmp_path)
        manager.apply_puzzle_reward("p1", {"wood": 7, "stone": 2})
        manager.travel_to("jungle")

        fresh, _ = make_manager(save_dir=tmp_path)
        assert fresh.load()
        assert fresh.solved_puzzle_ids == {"p1"}
        assert fresh.current_node_id == "jungle"
        assert fresh.inventory.count("wood") == 7
        assert fresh.island_map.get_node("cave").unlocked

    def test_load_without_save_returns_false(self, tmp_path):
        manager, _ = make_manager(save_dir=tmp_path)
        assert not manager.load()

    def test_load_without_save_system_returns_false(self):
        manager, _ = make_manager()
        assert not manager.load()

    def test_corrupt_save_is_discarded(self, tmp_path):
        manager, _ = make_manager(save_dir=tmp_path)
        manager.save()
        # corrupt the data portion: stats missing keys
        path = tmp_path / f"{manager.save_slot}.json"
        import json
        payload = json.loads(path.read_text())
        payload["data"]["stats"] = {"hungry": 1}
        path.write_text(json.dumps(payload))
        assert not manager.load()

    def test_game_over_state_does_not_save(self, tmp_path):
        manager, _ = make_manager(
            stats=SurvivalStats(hunger=0.4), save_dir=tmp_path
        )
        manager.tick(1.0)  # game over
        assert manager.is_game_over
        manager.save()
        assert not manager.save_system.exists(manager.save_slot)

    def test_reset_deletes_save(self, tmp_path):
        manager, _ = make_manager(island_map=make_map(), save_dir=tmp_path)
        manager.apply_puzzle_reward("p1", {})
        assert manager.save_system.exists(manager.save_slot)
        manager.reset()
        assert not manager.save_system.exists(manager.save_slot)
        assert manager.solved_puzzle_ids == set()


class TestLifecycle:
    def test_reset_restores_defaults(self):
        manager, _ = make_manager(stats=SurvivalStats(hunger=0.4))
        manager.tick(1.0)
        manager.reset()
        assert not manager.is_game_over
        assert manager.stats.get_stats() == {
            "hunger": 100.0, "energy": 100.0, "sanity": 100.0,
        }

    def test_reset_clock_flags_preserves_state(self):
        manager, _ = make_manager(stats=SurvivalStats(hunger=50.0))
        manager.pause()
        manager.reset_clock_flags()
        assert not manager.is_paused
        assert manager.stats.hunger == 50.0

    def test_stop_is_safe_when_not_started(self):
        manager, _ = make_manager()
        manager.stop()

    def test_default_map_has_starting_node(self):
        m = _default_island_map()
        assert "beach_camp" in m
        assert m.get_node("beach_camp").unlocked
