"""In-app purchase handling via Google Play Billing.

On Android this uses ``pyjnius`` to drive the Play Billing Library; elsewhere
(desktop dev, tests) it runs in a dry-run mode that tracks purchases locally
without touching any store, so game logic can be developed and tested
end-to-end.
"""

from __future__ import annotations

from typing import Callable, Optional

from utils.logger import get_logger

logger = get_logger("purchases")

try:  # Only available inside the Android runtime
    from jnius import autoclass  # type: ignore

    _ANDROID = True
except ImportError:
    autoclass = None  # type: ignore[assignment]
    _ANDROID = False


class PurchaseResult:
    def __init__(self, product_id: str, success: bool, message: str = "") -> None:
        self.product_id = product_id
        self.success = success
        self.message = message

    def __repr__(self) -> str:
        return (
            f"PurchaseResult({self.product_id!r}, "
            f"{'success' if self.success else 'failed'})"
        )


class PurchaseHandler:
    """Facade over Play Billing with an offline dry-run fallback.

    Args:
        on_purchase: Called with :class:`PurchaseResult` when a purchase flow
            completes (successfully or not).
    """

    def __init__(
        self, on_purchase: Optional[Callable[[PurchaseResult], None]] = None
    ) -> None:
        self._on_purchase = on_purchase
        self._owned: set[str] = set()
        self._billing_client = None
        if not _ANDROID:
            logger.info("Play Billing unavailable (not Android) — dry-run mode")

    @property
    def is_live(self) -> bool:
        """True only when talking to the real Play Billing library."""
        return self._billing_client is not None

    def connect(self) -> bool:
        """Initialise the billing client. Returns False in dry-run mode."""
        if not _ANDROID:
            return False
        if self._billing_client is not None:
            return True
        try:
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            helper = autoclass("org.kivy.iap.BillingHelper")
            self._billing_client = helper(activity)
        except Exception:  # noqa: BLE001 - jnius failures are broad
            logger.exception("Failed to init Play Billing; staying in dry-run")
            self._billing_client = None
        return self._billing_client is not None

    def query_owned(self) -> set[str]:
        """Owned product ids. In dry-run mode this is the local ledger."""
        if self.is_live:
            self._owned = set(self._billing_client.queryOwnedSkus())  # type: ignore[union-attr]
        return set(self._owned)

    def buy(self, product_id: str) -> PurchaseResult:
        """Start a purchase flow for ``product_id``.

        Live mode delegates to Play Billing (result arrives asynchronously via
        the callback). Dry-run completes immediately and records ownership.
        """
        if not product_id:
            raise ValueError("product_id must be non-empty")

        if not self.is_live:
            result = PurchaseResult(product_id, True, "dry-run purchase")
            self._owned.add(product_id)
        else:
            self._billing_client.launchBillingFlow(product_id)  # type: ignore[union-attr]
            result = PurchaseResult(product_id, True, "billing flow launched")

        logger.info("buy(%s) -> %s", product_id, result.message)
        if self._on_purchase is not None:
            self._on_purchase(result)
        return result
