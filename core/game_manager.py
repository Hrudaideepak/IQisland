"""Central game loop coordinator.

The manager owns the player's survival stats, inventory, island map and
weather; advances the simulation on a fixed interval; applies puzzle
rewards; and broadcasts lifecycle events on the shared
:class:`~core.event_bus.EventBus`. It deliberately knows nothing about Kivy
screens — the UI layer subscribes to these events.

Events dispatched:
    EVENT_STATS_UPDATED    -- every tick, with a stats snapshot dict.
    EVENT_GAME_OVER        -- exactly once, when any stat first reaches zero.
    EVENT_PUZZLE_SOLVED    -- after a solved puzzle's rewards are applied.
    EVENT_PLAYER_MOVED     -- after the player travels to another map node.
    EVENT_WEATHER_CHANGED  -- when the weather type changes, with the new type.
"""

from __future__ import annotations

from typing import Any, Optional

from core.constants import (
    AUTOSAVE_SLOT,
    EVENT_GAME_OVER,
    EVENT_PLAYER_MOVED,
    EVENT_PUZZLE_SOLVED,
    EVENT_STATS_UPDATED,
    EVENT_WEATHER_CHANGED,
    STAT_MAX,
    STAT_REWARD_KEYS,
    TICK_INTERVAL,
)
from core.event_bus import EventBus
from core.inventory import Inventory
from core.save_system import SaveSystem
from core.survival_stats import SurvivalStats
from island.island_map import IslandMap
from island.weather import WeatherSystem, WeatherType
from utils.logger import get_logger

logger = get_logger("game_manager")

# Seconds of game time between weather transition rolls.
WEATHER_ROLL_INTERVAL = 60.0


class GameManager:
    """Owns the full mutable game state and the recurring game tick."""

    def __init__(
        self,
        event_bus: EventBus,
        stats: Optional[SurvivalStats] = None,
        inventory: Optional[Inventory] = None,
        island_map: Optional[IslandMap] = None,
        weather: Optional[WeatherSystem] = None,
        save_system: Optional[SaveSystem] = None,
    ) -> None:
        self.event_bus = event_bus
        self.stats = stats if stats is not None else SurvivalStats()
        self.inventory = inventory if inventory is not None else Inventory()
        self.island_map = island_map if island_map is not None else IslandMap()
        self.weather = weather if weather is not None else WeatherSystem()
        self.save_system = save_system
        self.save_slot = AUTOSAVE_SLOT

        self.current_node_id: Optional[str] = self._first_unlocked_node()
        self.solved_puzzle_ids: set[str] = set()
        self.is_paused = False
        self.is_game_over = False
        self._clock_event = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def start(self, interval: float = TICK_INTERVAL) -> None:
        """Schedule the recurring tick. Safe to call more than once.

        The Kivy import is deferred so the core game logic stays usable (and
        testable) in environments where Kivy is not installed.
        """
        if self._clock_event is None:
            from kivy.clock import Clock

            self._clock_event = Clock.schedule_interval(self.tick, interval)

    def stop(self) -> None:
        """Cancel the recurring tick."""
        if self._clock_event is not None:
            self._clock_event.cancel()
            self._clock_event = None

    def pause(self) -> None:
        self.is_paused = True

    def resume(self) -> None:
        self.is_paused = False

    def reset_clock_flags(self) -> None:
        """Clear paused/game-over flags without touching loaded state.

        Used when continuing from a save so the tick loop runs again.
        """
        self.is_game_over = False
        self.is_paused = False

    def reset(self) -> None:
        """Start a brand-new game: fresh stats, inventory and map state."""
        self.stats = SurvivalStats(STAT_MAX, STAT_MAX, STAT_MAX)
        self.inventory = Inventory()
        self.island_map = _default_island_map()
        self.solved_puzzle_ids = set()
        self.current_node_id = self._first_unlocked_node()
        self.is_game_over = False
        self.is_paused = False
        if self.save_system is not None:
            self.save_system.delete(self.save_slot)

    # ------------------------------------------------------------------
    # Game loop
    # ------------------------------------------------------------------
    def tick(self, dt: float) -> None:
        """Advance the simulation. Called by Kivy's clock every interval."""
        if self.is_paused or self.is_game_over:
            return

        game_over = self.stats.tick(dt, multipliers=self.weather.effects())
        self._roll_weather(dt)
        self.event_bus.dispatch(EVENT_STATS_UPDATED, self.stats.get_stats())

        if game_over and not self.is_game_over:
            self.is_game_over = True
            logger.info("Game over: a survival stat reached zero")
            self.event_bus.dispatch(EVENT_GAME_OVER, self.stats.get_stats())
            self.stop()

    def _roll_weather(self, dt: float) -> None:
        changed = self.weather.update(dt, interval=WEATHER_ROLL_INTERVAL)
        if changed:
            logger.info("Weather changed to %s", self.weather.current.value)
            self.event_bus.dispatch(EVENT_WEATHER_CHANGED, self.weather.current.value)

    # ------------------------------------------------------------------
    # Puzzles and rewards
    # ------------------------------------------------------------------
    def apply_puzzle_reward(
        self, puzzle_id: str, reward: dict[str, Any]
    ) -> dict[str, Any]:
        """Apply a puzzle's reward: stat keys heal stats, others fill the bag.

        Marks the puzzle solved and unlocks the neighbours of its map node.
        Returns the parts of the reward that were actually applied, so the UI
        can show exactly what the player gained.
        """
        applied: dict[str, Any] = {"stats": {}, "items": {}}
        for key, amount in reward.items():
            if key in STAT_REWARD_KEYS:
                self.stats.modify(key, float(amount))
                applied["stats"][key] = amount
            else:
                added = self.inventory.add(key, int(amount))
                if added:
                    applied["items"][key] = added

        self.solved_puzzle_ids.add(puzzle_id)

        # Unlock travel onwards from the node that held this puzzle.
        unlocked: list[str] = []
        for node in self.island_map:
            if node.puzzle_id == puzzle_id:
                unlocked = self.island_map.unlock_neighbors(node.node_id)
                break

        payload = {"puzzle_id": puzzle_id, "applied": applied, "unlocked": unlocked}
        logger.info("Puzzle %r solved: %s", puzzle_id, payload)
        self.event_bus.dispatch(EVENT_PUZZLE_SOLVED, payload)
        self.save()
        return applied

    # ------------------------------------------------------------------
    # Travel
    # ------------------------------------------------------------------
    def travel_to(self, node_id: str) -> None:
        """Move the player to an unlocked, adjacent map node."""
        node = self.island_map.get_node(node_id)  # raises KeyError if unknown
        if not node.unlocked:
            raise ValueError(f"Node {node_id!r} is locked")
        if self.current_node_id is not None and node_id != self.current_node_id:
            if node_id not in self.island_map.neighbors(self.current_node_id):
                raise ValueError(
                    f"Cannot travel from {self.current_node_id!r} to {node_id!r}: "
                    "nodes are not connected"
                )
        self.current_node_id = node_id
        self.event_bus.dispatch(EVENT_PLAYER_MOVED, {"node_id": node_id})
        self.save()

    # ------------------------------------------------------------------
    # Save / load
    # ------------------------------------------------------------------
    def to_save_dict(self) -> dict[str, Any]:
        return {
            "stats": self.stats.get_stats(),
            "inventory": self.inventory.to_dict(),
            "nodes": [n.to_dict() for n in self.island_map],
            "edges": [
                [node_id, n]
                for node_id in (n.node_id for n in self.island_map)
                for n in self.island_map.neighbors(node_id)
                if node_id < n  # each undirected edge once
            ],
            "solved_puzzle_ids": sorted(self.solved_puzzle_ids),
            "current_node_id": self.current_node_id,
            "weather": self.weather.current.value,
            "is_game_over": self.is_game_over,
        }

    def save(self) -> None:
        """Persist current state; silently skipped without a save system."""
        if self.save_system is None or self.is_game_over:
            return
        try:
            self.save_system.save(self.save_slot, self.to_save_dict())
        except Exception:  # noqa: BLE001 - save failure must never crash a game
            logger.exception("Failed to save game")

    def load(self) -> bool:
        """Restore state from the autosave slot. False if there is no save."""
        if self.save_system is None or not self.save_system.exists(self.save_slot):
            return False
        data = self.save_system.load(self.save_slot)
        try:
            s = data["stats"]
            self.stats = SurvivalStats(s["hunger"], s["energy"], s["sanity"])
            self.inventory = Inventory.from_dict(data["inventory"])
            self.island_map = IslandMap.from_dict(
                {"nodes": data["nodes"], "edges": data["edges"]}
            )
            self.solved_puzzle_ids = set(data["solved_puzzle_ids"])
            self.current_node_id = data["current_node_id"]
            self.weather = WeatherSystem(WeatherType(data.get("weather", "clear")))
            self.is_game_over = bool(data.get("is_game_over", False))
        except (KeyError, ValueError, TypeError) as exc:
            logger.warning("Corrupt save discarded: %s", exc)
            return False
        return True

    # ------------------------------------------------------------------
    def _first_unlocked_node(self) -> Optional[str]:
        unlocked = self.island_map.unlocked_nodes()
        return unlocked[0].node_id if unlocked else None


def _default_island_map() -> IslandMap:
    """The built-in starting map, used for new games and tests."""
    return IslandMap.from_dict(
        {
            "nodes": [
                {"node_id": "beach_camp", "name": "Beach Camp",
                 "node_type": "shelter", "unlocked": True},
                {"node_id": "jungle_edge", "name": "Jungle Edge",
                 "node_type": "resource", "unlocked": True},
            ],
            "edges": [["beach_camp", "jungle_edge"]],
        }
    )
