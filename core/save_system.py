"""Save / load game state to versioned JSON files.

Writes are atomic (write to a temp file then rename) so a crash mid-save can
never corrupt the previous good save.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from utils.json_loader import load_json
from utils.logger import get_logger

logger = get_logger("save_system")

SAVE_VERSION = 1


class SaveSystem:
    """Manages save slots stored as ``<slot>.json`` inside a directory."""

    def __init__(self, save_dir: str | Path = "saves") -> None:
        self.save_dir = Path(save_dir)

    def _slot_path(self, slot: str) -> Path:
        if not slot or slot != os.path.basename(slot):
            raise ValueError(f"Invalid slot name: {slot!r}")
        return self.save_dir / f"{slot}.json"

    def save(self, slot: str, data: dict[str, Any]) -> Path:
        """Atomically persist ``data`` under ``slot``."""
        path = self._slot_path(slot)
        self.save_dir.mkdir(parents=True, exist_ok=True)
        payload = {"version": SAVE_VERSION, "data": data}

        tmp_path = path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp_path.replace(path)  # atomic on POSIX and Windows
        logger.info("Saved slot %r to %s", slot, path)
        return path

    def load(self, slot: str) -> dict[str, Any]:
        """Load a slot, checking the save-version for compatibility."""
        payload = load_json(self._slot_path(slot))
        version = payload.get("version", 0)
        if version > SAVE_VERSION:
            raise ValueError(
                f"Save slot {slot!r} was written by a newer version "
                f"({version} > {SAVE_VERSION})"
            )
        return payload.get("data", {})

    def exists(self, slot: str) -> bool:
        return self._slot_path(slot).is_file()

    def delete(self, slot: str) -> bool:
        """Remove a slot; True if one was actually deleted."""
        path = self._slot_path(slot)
        if path.is_file():
            path.unlink()
            return True
        return False
