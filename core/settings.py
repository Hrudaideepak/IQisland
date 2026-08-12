"""User-configurable settings with JSON persistence."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from utils.json_loader import load_json_or_default
from utils.logger import get_logger

logger = get_logger("settings")

DEFAULT_SETTINGS: dict[str, Any] = {
    "music_volume": 0.8,
    "sfx_volume": 1.0,
    "hints_enabled": True,
    "language": "en",
}


class Settings:
    """A thin validated wrapper around a settings dict.

    Unknown keys are rejected so typos fail loudly instead of silently
    becoming dead settings.
    """

    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._values: dict[str, Any] = dict(DEFAULT_SETTINGS)
        if initial:
            for key, value in initial.items():
                self.set(key, value)

    def get(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def set(self, key: str, value: Any) -> None:
        if key not in DEFAULT_SETTINGS:
            raise KeyError(f"Unknown setting: {key!r}")
        self._validate(key, value)
        self._values[key] = value

    def as_dict(self) -> dict[str, Any]:
        return dict(self._values)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    @classmethod
    def load(cls, path: str | Path) -> "Settings":
        data = load_json_or_default(path, default={})
        settings = cls()
        for key, value in data.items():
            try:
                settings.set(key, value)
            except (KeyError, ValueError, TypeError):
                logger.warning("Ignoring invalid saved setting %r=%r", key, value)
        return settings

    def save(self, path: str | Path) -> None:
        import json

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self._values, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    @staticmethod
    def _validate(key: str, value: Any) -> None:
        if key in ("music_volume", "sfx_volume"):
            if not isinstance(value, (int, float)) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{key} must be a number in [0.0, 1.0], got {value!r}")
        elif key == "hints_enabled":
            if not isinstance(value, bool):
                raise ValueError(f"hints_enabled must be a bool, got {value!r}")
