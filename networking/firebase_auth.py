"""Authentication wrapper around Firebase Auth.

Currently implements anonymous sign-in as a development stub; swap the bodies
for real Firebase REST calls when the backend keys are available.
"""

from __future__ import annotations

import uuid
from typing import Optional

from utils.logger import get_logger

logger = get_logger("firebase_auth")


class FirebaseAuth:
    """Holds the current user's identity and ID token."""

    def __init__(self) -> None:
        self.user_id: Optional[str] = None
        self.token: Optional[str] = None

    @property
    def is_signed_in(self) -> bool:
        return self.user_id is not None

    def sign_in_anonymously(self) -> str:
        """Sign in anonymously (stub: generates a local placeholder id)."""
        self.user_id = f"anon_{uuid.uuid4().hex[:12]}"
        self.token = f"stub_token_{uuid.uuid4().hex}"
        logger.info("Signed in anonymously as %s", self.user_id)
        return self.user_id

    def sign_out(self) -> None:
        """Clear the current session."""
        self.user_id = None
        self.token = None

    def get_token(self) -> str:
        """Return the current ID token, raising if signed out.

        Callers should never silently send 'None' as a credential.
        """
        if self.token is None:
            raise RuntimeError("Not signed in; call sign_in_anonymously() first")
        return self.token
