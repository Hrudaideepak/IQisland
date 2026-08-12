"""The island map: a graph of connected :class:`MapNode` locations."""

from __future__ import annotations

from collections import deque
from typing import Any, Iterator

from island.map_node import MapNode


class IslandMap:
    """An undirected graph of map nodes with traversal helpers.

    Nodes are added explicitly; edges are created with :meth:`connect`.
    All lookups raise :class:`KeyError` for unknown node ids rather than
    failing silently with a cryptic error later.
    """

    def __init__(self) -> None:
        self._nodes: dict[str, MapNode] = {}
        self._edges: dict[str, set[str]] = {}

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def add_node(self, node: MapNode) -> None:
        if node.node_id in self._nodes:
            raise ValueError(f"Duplicate node id: {node.node_id!r}")
        self._nodes[node.node_id] = node
        self._edges[node.node_id] = set()

    def connect(self, a: str, b: str) -> None:
        """Create a bidirectional edge between two existing nodes."""
        self._require(a)
        self._require(b)
        if a == b:
            raise ValueError("Cannot connect a node to itself")
        self._edges[a].add(b)
        self._edges[b].add(a)

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def get_node(self, node_id: str) -> MapNode:
        self._require(node_id)
        return self._nodes[node_id]

    def neighbors(self, node_id: str) -> tuple[str, ...]:
        self._require(node_id)
        return tuple(sorted(self._edges[node_id]))

    def reachable_from(self, start: str) -> set[str]:
        """All node ids reachable from ``start`` (BFS, includes start)."""
        self._require(start)
        visited = {start}
        queue: deque[str] = deque([start])
        while queue:
            current = queue.popleft()
            for nxt in self._edges[current]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return visited

    def unlocked_nodes(self) -> list[MapNode]:
        return [node for node in self._nodes.values() if node.unlocked]

    def __contains__(self, node_id: str) -> bool:
        return node_id in self._nodes

    def __len__(self) -> int:
        return len(self._nodes)

    def __iter__(self) -> Iterator[MapNode]:
        return iter(self._nodes.values())

    # ------------------------------------------------------------------
    # Progression
    # ------------------------------------------------------------------
    def unlock(self, node_id: str) -> None:
        self._require(node_id)
        self._nodes[node_id].unlocked = True

    def unlock_neighbors(self, node_id: str) -> list[str]:
        """Unlock every direct neighbour; returns the newly-unlocked ids."""
        newly = [n for n in self.neighbors(node_id) if not self._nodes[n].unlocked]
        for n in newly:
            self._nodes[n].unlocked = True
        return newly

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "IslandMap":
        """Build a map from ``{"nodes": [...], "edges": [[a, b], ...]}``."""
        island_map = cls()
        for node_data in data.get("nodes", []):
            island_map.add_node(MapNode.from_dict(node_data))
        for edge in data.get("edges", []):
            island_map.connect(edge[0], edge[1])
        return island_map

    def _require(self, node_id: str) -> None:
        if node_id not in self._nodes:
            raise KeyError(f"Unknown map node: {node_id!r}")
