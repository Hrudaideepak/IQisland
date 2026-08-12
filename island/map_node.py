"""A single node on the island map graph."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class MapNode:
    """A location the player can visit.

    Attributes:
        node_id: Unique identifier, e.g. ``"beach"``.
        name: Human-readable label shown in the UI.
        node_type: Category such as ``"shelter"``, ``"puzzle"`` or ``"resource"``
            — used by the UI to pick an icon.
        unlocked: Whether the player can currently travel here.
        puzzle_id: Optional puzzle triggered when visiting this node.
        metadata: Free-form extra data (resource yields, flavour text, ...).
    """

    node_id: str
    name: str
    node_type: str = "location"
    unlocked: bool = False
    puzzle_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.node_id:
            raise ValueError("node_id must be non-empty")

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "name": self.name,
            "node_type": self.node_type,
            "unlocked": self.unlocked,
            "puzzle_id": self.puzzle_id,
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "MapNode":
        return cls(
            node_id=data["node_id"],
            name=data.get("name", data["node_id"]),
            node_type=data.get("node_type", "location"),
            unlocked=bool(data.get("unlocked", False)),
            puzzle_id=data.get("puzzle_id"),
            metadata=dict(data.get("metadata", {})),
        )
