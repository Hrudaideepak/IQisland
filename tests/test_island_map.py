"""Tests for island.map_node.MapNode and island.island_map.IslandMap."""

import json
from pathlib import Path

import pytest

from island.island_map import IslandMap
from island.map_node import MapNode


def make_map() -> IslandMap:
    m = IslandMap()
    m.add_node(MapNode("a", "Alpha", unlocked=True))
    m.add_node(MapNode("b", "Beta"))
    m.add_node(MapNode("c", "Gamma"))
    return m


def test_node_requires_id():
    with pytest.raises(ValueError):
        MapNode("", "Nowhere")


def test_add_duplicate_node_raises():
    m = make_map()
    with pytest.raises(ValueError):
        m.add_node(MapNode("a", "Duplicate"))


def test_connect_creates_bidirectional_edge():
    m = make_map()
    m.connect("a", "b")
    assert m.neighbors("a") == ("b",)
    assert m.neighbors("b") == ("a",)


def test_connect_unknown_node_raises():
    m = make_map()
    with pytest.raises(KeyError):
        m.connect("a", "zzz")


def test_self_connection_rejected():
    m = make_map()
    with pytest.raises(ValueError):
        m.connect("a", "a")


def test_get_unknown_node_raises():
    m = make_map()
    with pytest.raises(KeyError):
        m.get_node("nope")


def test_reachable_from_traverses_graph():
    m = make_map()
    m.connect("a", "b")
    m.connect("b", "c")
    assert m.reachable_from("a") == {"a", "b", "c"}
    assert m.reachable_from("c") == {"a", "b", "c"}


def test_unlock_neighbors_only_returns_newly_unlocked():
    m = make_map()
    m.connect("a", "b")
    m.connect("a", "c")
    m.unlock("c")
    newly = m.unlock_neighbors("a")
    assert newly == ["b"]
    assert m.get_node("b").unlocked
    assert m.get_node("c").unlocked


def test_unlocked_nodes():
    m = make_map()
    assert [n.node_id for n in m.unlocked_nodes()] == ["a"]


def test_from_dict_builds_graph_and_restores_unlocked():
    data = {
        "nodes": [
            {"node_id": "x", "name": "X", "unlocked": True},
            {"node_id": "y", "name": "Y", "node_type": "puzzle",
             "puzzle_id": "logic_001"},
        ],
        "edges": [["x", "y"]],
    }
    m = IslandMap.from_dict(data)
    assert len(m) == 2
    assert m.get_node("x").unlocked
    assert m.get_node("y").puzzle_id == "logic_001"
    assert m.neighbors("x") == ("y",)


def test_shipped_location_data_is_valid_and_connected():
    path = Path(__file__).parent.parent / "data" / "location_data.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    m = IslandMap.from_dict(data)
    assert len(m) == len(data["nodes"])
    # Every node must be reachable from the starting camp.
    assert m.reachable_from("beach_camp") == {n["node_id"] for n in data["nodes"]}


def test_node_serialisation_round_trip():
    node = MapNode("n1", "Node", node_type="puzzle", unlocked=True,
                   puzzle_id="p1", metadata={"k": "v"})
    assert MapNode.from_dict(node.to_dict()) == node
