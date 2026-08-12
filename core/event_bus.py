"""A small synchronous publish/subscribe event bus."""

from __future__ import annotations

from typing import Any, Callable, Iterable

from utils.logger import get_logger

logger = get_logger("event_bus")

Listener = Callable[[Any], None]


class EventBus:
    """Decouples event producers from consumers.

    Listeners are plain callables taking a single ``data`` argument (which may
    be None). Dispatch is synchronous and safe against listeners mutating the
    subscription lists while an event is being dispatched: each dispatch
    iterates over a snapshot of the current listeners.
    """

    def __init__(self) -> None:
        self._listeners: dict[str, list[Listener]] = {}

    def subscribe(self, event_type: str, listener: Listener) -> None:
        """Register ``listener`` for ``event_type`` (idempotent)."""
        listeners = self._listeners.setdefault(event_type, [])
        if listener not in listeners:
            listeners.append(listener)

    def unsubscribe(self, event_type: str, listener: Listener) -> None:
        """Remove ``listener``; silently ignores unknown subscriptions."""
        listeners = self._listeners.get(event_type)
        if not listeners:
            return
        try:
            listeners.remove(listener)
        except ValueError:
            pass
        if not listeners:
            del self._listeners[event_type]

    def dispatch(self, event_type: str, data: Any = None) -> None:
        """Call every listener registered for ``event_type`` with ``data``.

        A misbehaving listener is logged and skipped so it cannot prevent the
        remaining listeners from receiving the event.
        """
        for listener in tuple(self._listeners.get(event_type, ())):
            try:
                listener(data)
            except Exception:  # noqa: BLE001 - event isolation is deliberate
                logger.exception("Listener %r failed for event %r", listener, event_type)

    def listeners(self, event_type: str) -> Iterable[Listener]:
        """Return a snapshot of the listeners for ``event_type``."""
        return tuple(self._listeners.get(event_type, ()))

    def listener_count(self, event_type: str) -> int:
        """Number of listeners currently registered for ``event_type``."""
        return len(self._listeners.get(event_type, ()))

    def clear(self) -> None:
        """Remove every subscription (useful in tests and on shutdown)."""
        self._listeners.clear()
