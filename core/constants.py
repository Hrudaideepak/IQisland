"""Shared game constants.

Centralising these avoids magic numbers scattered across gameplay code and
makes balancing values easy to tune in one place.
"""

# --- Survival stats --------------------------------------------------------
STAT_MAX = 100.0
STAT_MIN = 0.0

# Per-second decay rates while the game is running.
HUNGER_DECAY_PER_SECOND = 0.5
ENERGY_DECAY_PER_SECOND = 0.2
SANITY_DECAY_PER_SECOND = 0.1

# Below this threshold a stat is considered "critical".
CRITICAL_THRESHOLD = 20.0
# Extra sanity decay applied per stat that is critical.
SANITY_DECAY_PER_CRITICAL_STAT = 0.5

# --- Events dispatched on the EventBus -------------------------------------
EVENT_STATS_UPDATED = "STATS_UPDATED"
EVENT_GAME_OVER = "GAME_OVER"
EVENT_PUZZLE_SOLVED = "PUZZLE_SOLVED"
EVENT_PLAYER_MOVED = "PLAYER_MOVED"
EVENT_WEATHER_CHANGED = "WEATHER_CHANGED"

# Number of seconds between game ticks.
TICK_INTERVAL = 1.0

# Rewards with these keys modify survival stats; anything else is an item.
STAT_REWARD_KEYS = ("hunger", "energy", "sanity")

# Default save slot used for the automatic save.
AUTOSAVE_SLOT = "autosave"
