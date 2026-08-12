"""Player survival statistics (hunger, energy, sanity)."""

from __future__ import annotations

from core.constants import (
    CRITICAL_THRESHOLD,
    ENERGY_DECAY_PER_SECOND,
    HUNGER_DECAY_PER_SECOND,
    SANITY_DECAY_PER_CRITICAL_STAT,
    SANITY_DECAY_PER_SECOND,
    STAT_MAX,
    STAT_MIN,
)
from utils.math_utils import clamp


class SurvivalStats:
    """Tracks hunger, energy and sanity and decays them over time.

    All stats are floats in the inclusive range [STAT_MIN, STAT_MAX].
    """

    __slots__ = ("hunger", "energy", "sanity")

    def __init__(
        self,
        hunger: float = STAT_MAX,
        energy: float = STAT_MAX,
        sanity: float = STAT_MAX,
    ) -> None:
        self.hunger = clamp(hunger, STAT_MIN, STAT_MAX)
        self.energy = clamp(energy, STAT_MIN, STAT_MAX)
        self.sanity = clamp(sanity, STAT_MIN, STAT_MAX)

    def tick(
        self,
        delta_time: float,
        multipliers: dict[str, float] | None = None,
    ) -> bool:
        """Advance the simulation by ``delta_time`` seconds.

        Hunger and energy decay at a constant rate. Sanity decays faster for
        every other stat that has dropped below the critical threshold.

        Args:
            delta_time: Elapsed seconds (must be >= 0).
            multipliers: Optional per-stat decay multipliers (e.g. from the
                weather system). 1.0 is neutral, > 1 drains faster.

        Returns:
            True if any stat has reached zero (i.e. game over).
        """
        if delta_time < 0:
            raise ValueError("delta_time must not be negative")
        mult = multipliers or {}

        self.hunger -= HUNGER_DECAY_PER_SECOND * mult.get("hunger", 1.0) * delta_time
        self.energy -= ENERGY_DECAY_PER_SECOND * mult.get("energy", 1.0) * delta_time

        sanity_decay = SANITY_DECAY_PER_SECOND
        if self.hunger < CRITICAL_THRESHOLD:
            sanity_decay += SANITY_DECAY_PER_CRITICAL_STAT
        if self.energy < CRITICAL_THRESHOLD:
            sanity_decay += SANITY_DECAY_PER_CRITICAL_STAT
        self.sanity -= sanity_decay * mult.get("sanity", 1.0) * delta_time

        self._clamp_all()
        return self.is_game_over

    @property
    def is_game_over(self) -> bool:
        """True when any stat has been fully depleted."""
        return self.hunger <= STAT_MIN or self.energy <= STAT_MIN or self.sanity <= STAT_MIN

    def modify(self, stat: str, amount: float) -> None:
        """Add ``amount`` to a stat (negative values subtract), clamped."""
        try:
            current = getattr(self, stat)
        except AttributeError:
            raise ValueError(f"Unknown stat: {stat!r}") from None
        setattr(self, stat, current + amount)
        self._clamp_all()

    def get_stats(self) -> dict[str, float]:
        """Return a snapshot of all stats as a plain dict."""
        return {
            "hunger": self.hunger,
            "energy": self.energy,
            "sanity": self.sanity,
        }

    def _clamp_all(self) -> None:
        self.hunger = clamp(self.hunger, STAT_MIN, STAT_MAX)
        self.energy = clamp(self.energy, STAT_MIN, STAT_MAX)
        self.sanity = clamp(self.sanity, STAT_MIN, STAT_MAX)
