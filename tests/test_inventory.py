"""Tests for core.inventory.Inventory."""

import pytest

from core.inventory import Inventory


def test_add_and_count():
    inv = Inventory()
    assert inv.add("wood", 3) == 3
    assert inv.count("wood") == 3
    assert inv.has("wood", 3)
    assert not inv.has("wood", 4)


def test_remove_reduces_stack_and_returns_true():
    inv = Inventory()
    inv.add("wood", 5)
    assert inv.remove("wood", 2)
    assert inv.count("wood") == 3


def test_remove_fails_when_insufficient():
    inv = Inventory()
    inv.add("wood", 2)
    assert not inv.remove("wood", 3)
    assert inv.count("wood") == 2


def test_remove_last_item_frees_slot():
    inv = Inventory()
    inv.add("wood", 2)
    inv.remove("wood", 2)
    assert inv.count("wood") == 0
    assert inv.slots_used == 0
    assert "wood" not in inv


def test_capacity_blocks_new_items_when_full():
    inv = Inventory(capacity=1)
    assert inv.add("wood", 1) == 1
    assert inv.is_full
    assert inv.add("stone", 1) == 0  # refused
    assert inv.count("stone") == 0


def test_capacity_still_allows_stacking_existing_item():
    inv = Inventory(capacity=1)
    inv.add("wood", 1)
    assert inv.add("wood", 4) == 4  # same slot, allowed
    assert inv.count("wood") == 5


def test_invalid_quantities_raise():
    inv = Inventory()
    with pytest.raises(ValueError):
        inv.add("wood", 0)
    with pytest.raises(ValueError):
        inv.remove("wood", -1)


def test_invalid_capacity_raises():
    with pytest.raises(ValueError):
        Inventory(capacity=0)


def test_serialisation_round_trip():
    inv = Inventory()
    inv.add("wood", 4)
    inv.add("stone", 2)
    clone = Inventory.from_dict(inv.to_dict())
    assert clone.to_dict() == {"wood": 4, "stone": 2}


def test_from_dict_rejects_bad_quantities():
    with pytest.raises(ValueError):
        Inventory.from_dict({"wood": -1})
    with pytest.raises(ValueError):
        Inventory.from_dict({"wood": "lots"})
