"""Safe JSON file loading with helpful errors.

An empty or malformed JSON file previously produced a confusing
``json.JSONDecodeError`` deep inside game code. These helpers raise
descriptive errors that name the offending file.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: str | Path) -> Any:
    """Load and parse a JSON file.

    Raises:
        FileNotFoundError: if ``path`` does not exist.
        ValueError: if the file is empty or contains invalid JSON.
    """
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"JSON file not found: {path}")

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"JSON file is empty: {path}")

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def load_json_or_default(path: str | Path, default: Any = None) -> Any:
    """Like :func:`load_json` but return ``default`` when the file is missing.

    Invalid JSON still raises — a corrupt file should never be silently
    swallowed.
    """
    try:
        return load_json(path)
    except FileNotFoundError:
        return default
