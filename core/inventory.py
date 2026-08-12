"""Player inventory: a capacity-limited collection of stacked items."""

from __future__ import annotations

from typing import Iterator


class Inventory:
    """Tracks item quantities with an optional total-slot capacity.

    Items are identified by string ids and stack in a single slot until
    ``max_stack`` is reached, after which a new slot is used.
    """

    def __init__(self, capacity: int | None = None, max_stack: int = 99) -> None:
        if capacity is not None and capacity <= 0:
            raise ValueError("capacity must be positive or None")
        if max_stack <= 0:
            raise ValueError("max_stack must be positive")
        self.capacity = capacity
        self.max_stack = max_stack
        self._items: dict[str, int] = {}

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def count(self, item_id: str) -> int:
        """How many of ``item_id`` are held."""
        return self._items.get(item_id, 0)

    def has(self, item_id: str, quantity: int = 1) -> bool:
        """True if at least ``quantity`` of ``item_id`` is held."""
        return self.count(item_id) >= quantity

    @property
    def slots_used(self) -> int:
        """Number of distinct item stacks in use."""
        return len(self._items)

    @property
    def is_full(self) -> bool:
        return self.capacity is not None and self.slots_used >= self.capacity

    def __contains__(self, item_id: str) -> bool:
        return self.has(item_id)

    def __iter__(self) -> Iterator[str]:
        return iter(self._items)

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------
    def add(self, item_id: str, quantity: int = 1) -> int:
        """Add items, respecting capacity.

        Returns the number actually added (may be less than requested —
        or 0 when the inventory is full and the item isn't already held).
        """
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if item_id not in self._items and self.is_full:
            return 0
        self._items[item_id] = self._items.get(item_id, 0) + quantity
        return quantity

    def remove(self, item_id: str, quantity: int = 1) -> bool:
        """Remove ``quantity`` of ``item_id``; False if not enough held."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if not self.has(item_id, quantity):
            return False
        remaining = self._items[item_id] - quantity
        if remaining == 0:
            del self._items[item_id]
        else:
            self._items[item_id] = remaining
        return True

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------
    def to_dict(self) -> dict[str, int]:
        return dict(self._items)

    @classmethod
    def from_dict(
        cls,
        data: dict[str, int],
        capacity: int | None = None,
        max_stack: int = 99,
    ) -> "Inventory":
        inv = cls(capacity=capacity, max_stack=max_stack)
        for item_id, quantity in data.items():
            if not isinstance(quantity, int) or quantity <= 0:
                raise ValueError(f"Invalid quantity for {item_id!r}: {quantity!r}")
            inv._items[item_id] = quantity
        return inv
