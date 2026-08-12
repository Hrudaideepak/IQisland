"""Central logging helpers.

Use :func:`get_logger` everywhere instead of creating ad-hoc loggers so the
application configures handlers exactly once.
"""

from __future__ import annotations

import logging

_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_configured = False


def _configure_root() -> None:
    global _configured
    if _configured:
        return
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    root = logging.getLogger("iqisland")
    root.addHandler(handler)
    root.setLevel(logging.INFO)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a logger under the shared ``iqisland`` namespace."""
    _configure_root()
    return logging.getLogger(f"iqisland.{name}")
