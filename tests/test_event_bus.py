"""Tests for core.event_bus.EventBus."""

from core.event_bus import EventBus


def test_subscribe_and_dispatch_calls_listener_with_data():
    bus = EventBus()
    received = []
    bus.subscribe("E", received.append)
    bus.dispatch("E", {"x": 1})
    assert received == [{"x": 1}]


def test_dispatch_defaults_data_to_none():
    bus = EventBus()
    received = []
    bus.subscribe("E", received.append)
    bus.dispatch("E")
    assert received == [None]


def test_dispatch_only_reaches_matching_event_type():
    bus = EventBus()
    received = []
    bus.subscribe("A", received.append)
    bus.dispatch("B")
    assert received == []


def test_subscribe_is_idempotent():
    bus = EventBus()
    listener = lambda data: None
    bus.subscribe("E", listener)
    bus.subscribe("E", listener)
    assert bus.listener_count("E") == 1


def test_unsubscribe_stops_delivery():
    bus = EventBus()
    received = []
    bus.subscribe("E", received.append)
    bus.unsubscribe("E", received.append)
    bus.dispatch("E")
    assert received == []
    assert bus.listener_count("E") == 0


def test_unsubscribe_unknown_listener_is_ignored():
    bus = EventBus()
    bus.unsubscribe("E", lambda data: None)  # must not raise
    bus.subscribe("E", lambda data: None)
    bus.unsubscribe("E", lambda data: None)  # not subscribed - still fine
    assert bus.listener_count("E") == 1


def test_unsubscribing_last_listener_removes_event_entry():
    bus = EventBus()
    listener = lambda data: None
    bus.subscribe("E", listener)
    bus.unsubscribe("E", listener)
    assert "E" not in bus._listeners


def test_failing_listener_does_not_block_others():
    bus = EventBus()
    received = []

    def bad(_data):
        raise RuntimeError("boom")

    bus.subscribe("E", bad)
    bus.subscribe("E", received.append)
    bus.dispatch("E", 42)
    assert received == [42]


def test_dispatch_uses_snapshot_so_listeners_can_unsubscribe_safely():
    bus = EventBus()
    received = []

    def self_removing(data):
        received.append(("first", data))
        bus.unsubscribe("E", self_removing)

    bus.subscribe("E", self_removing)
    bus.subscribe("E", lambda data: received.append(("second", data)))
    bus.dispatch("E", 1)
    bus.dispatch("E", 2)
    assert received == [("first", 1), ("second", 1), ("second", 2)]


def test_clear_removes_all_subscriptions():
    bus = EventBus()
    bus.subscribe("A", lambda d: None)
    bus.subscribe("B", lambda d: None)
    bus.clear()
    assert bus.listener_count("A") == 0
    assert bus.listener_count("B") == 0
