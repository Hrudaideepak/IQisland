"""HTTP client for the IQIsland Cloud Functions backend."""

from __future__ import annotations

from typing import Any, Callable, Optional

from utils.logger import get_logger

logger = get_logger("api_client")


class APIClient:
    """Calls backend endpoints (verify solutions, sync progress, ...).

    A ``transport`` callable can be injected for testing; it receives the
    endpoint name and payload and returns the decoded response. The default
    transport is an offline stub so the game remains playable without a
    network connection until real HTTP wiring lands.
    """

    def __init__(
        self,
        base_url: str,
        transport: Optional[Callable[[str, dict], dict]] = None,
    ) -> None:
        if not base_url:
            raise ValueError("base_url must be a non-empty string")
        self.base_url = base_url.rstrip("/")
        self._transport = transport or self._offline_stub

    def verify_solution(
        self, puzzle_id: str, user_solution: Any
    ) -> dict[str, Any]:
        """Ask the backend to validate a puzzle solution."""
        if not puzzle_id:
            raise ValueError("puzzle_id must be non-empty")
        payload = {"puzzleId": puzzle_id, "userSolution": user_solution}
        logger.info("Verifying solution for %s via API", puzzle_id)
        return self._transport("verifySolution", payload)

    # ------------------------------------------------------------------
    @staticmethod
    def _offline_stub(endpoint: str, _payload: dict) -> dict[str, Any]:
        # NOTE: always reports success/fixed rewards. Replace with real HTTP
        # (e.g. requests/urllib calling self.base_url + endpoint) once the
        # backend is deployed; see firebase_backend/functions/src/index.ts.
        logger.warning(
            "APIClient offline stub handling %r — returning canned response",
            endpoint,
        )
        return {"success": True, "reward": {"wood": 5}}
