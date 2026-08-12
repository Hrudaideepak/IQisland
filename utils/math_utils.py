"""Small, dependency-free math helpers shared across the game."""

from __future__ import annotations


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Return ``value`` constrained to the inclusive range [minimum, maximum]."""
    if minimum > maximum:
        raise ValueError(f"minimum ({minimum}) must not exceed maximum ({maximum})")
    return max(minimum, min(maximum, value))


def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between ``a`` and ``b`` for ``t`` in [0, 1]."""
    return a + (b - a) * clamp(t, 0.0, 1.0)


def grid_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Manhattan distance between two grid cells."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
