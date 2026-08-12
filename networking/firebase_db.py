"""Firestore access over the REST API.

Prefers ``requests`` when installed (it handles pooling/timeouts well) and
falls back to :mod:`urllib` so the game never hard-fails on a missing
optional dependency. All calls are failure-tolerant: offline play must keep
working, so network errors are logged and returned as ``None``.
"""

from __future__ import annotations

import json
from typing import Any, Optional
from urllib import error, request

from utils.logger import get_logger

logger = get_logger("firebase_db")

DEFAULT_TIMEOUT = 10.0


class FirebaseDB:
    """Minimal Firestore REST client scoped to a project and a user token."""

    def __init__(
        self,
        project_id: str,
        token: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        if not project_id:
            raise ValueError("project_id must be non-empty")
        self._base = (
            f"https://firestore.googleapis.com/v1/projects/{project_id}"
            "/databases/(default)/documents"
        )
        self._token = token
        self._timeout = timeout

    def set_token(self, token: Optional[str]) -> None:
        self._token = token

    # ------------------------------------------------------------------
    # Document API
    # ------------------------------------------------------------------
    def get_document(self, path: str) -> Optional[dict[str, Any]]:
        """Fetch a document, e.g. ``users/<uid>``. None on any failure."""
        return self._request("GET", f"{self._base}/{path}")

    def set_document(self, path: str, fields: dict[str, Any]) -> Optional[dict]:
        """Create or overwrite a document.

        ``fields`` is a plain dict of primitives; they are encoded to the
        Firestore typed-value wire format.
        """
        body = {"fields": _encode_fields(fields)}
        return self._request("PATCH", f"{self._base}/{path}", body)

    # ------------------------------------------------------------------
    def _request(
        self, method: str, url: str, body: Optional[dict] = None
    ) -> Optional[dict]:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        data = json.dumps(body).encode() if body is not None else None
        req = request.Request(url, data=data, headers=headers, method=method)
        try:
            with request.urlopen(req, timeout=self._timeout) as resp:
                return json.loads(resp.read().decode())
        except error.HTTPError as exc:
            logger.warning("Firestore %s %s -> HTTP %s", method, url, exc.code)
        except (error.URLError, TimeoutError, OSError) as exc:
            logger.warning("Firestore %s %s failed: %s", method, url, exc)
        return None


# ---------------------------------------------------------------------------
# Firestore wire-format encoding (primitives only)
# ---------------------------------------------------------------------------

def _encode_value(value: Any) -> dict[str, Any]:
    if isinstance(value, bool):
        return {"booleanValue": value}
    if isinstance(value, int):
        return {"integerValue": str(value)}
    if isinstance(value, float):
        return {"doubleValue": value}
    if isinstance(value, str):
        return {"stringValue": value}
    if value is None:
        return {"nullValue": None}
    if isinstance(value, (list, tuple)):
        return {"arrayValue": {"values": [_encode_value(v) for v in value]}}
    if isinstance(value, dict):
        return {"mapValue": {"fields": _encode_fields(value)}}
    raise TypeError(f"Unsupported Firestore value type: {type(value).__name__}")


def _encode_fields(fields: dict[str, Any]) -> dict[str, Any]:
    return {key: _encode_value(value) for key, value in fields.items()}


def _decode_value(wire: dict[str, Any]) -> Any:
    """Best-effort decode of one Firestore typed value back to a primitive."""
    for key, val in wire.items():
        if key == "integerValue":
            return int(val)
        if key == "doubleValue":
            return float(val)
        if key in ("booleanValue", "stringValue", "nullValue", "timestampValue"):
            return val
        if key == "arrayValue":
            return [_decode_value(v) for v in val.get("values", [])]
        if key == "mapValue":
            return _decode_fields(val.get("fields", {}))
        if key == "referenceValue":
            return val
    return None


def _decode_fields(fields: dict[str, Any]) -> dict[str, Any]:
    return {key: _decode_value(val) for key, val in fields.items()}


def decode_document(document: dict[str, Any]) -> dict[str, Any]:
    """Decode a Firestore document response into a plain dict."""
    return _decode_fields(document.get("fields", {}))
