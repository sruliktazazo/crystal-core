"""Guarded Stripe Connect adapter for TEST MODE only."""
from decimal import Decimal
import os
import secrets


class StripeSandboxError(RuntimeError):
    pass


class StripeSandboxTool:
    def __init__(self, approvals, audit, stripe_client=None, env=None):
        self.approvals = approvals
        self.audit = audit
        self._stripe_client = stripe_client
        self._env = os.environ if env is None else env

    def _allowed_destinations(self):
        raw = self._env.get("STRIPE_TEST_ALLOWED_DESTINATIONS", "")
        return {item.strip() for item in raw.split(",") if item.strip()}

    def _client(self):
        key = self._env.get("STRIPE_SECRET_KEY", "")
        if not key.startswith("sk_test_"):
            raise StripeSandboxError("Stripe test-mode key required; live keys are rejected")
        if not self._allowed_destinations():
            raise StripeSandboxError("No test connected-account destination allowlist configured")
        if self._stripe_client is not None:
            return self._stripe_client
        try:
            import stripe
        except ImportError as exc:
            raise StripeSandboxError("Install the stripe package to use the Sandbox adapter") from exc
        stripe.api_key = key
        return stripe

    def create_test_transfer(self, actor, source_id, destination_id, amount, currency,
                             approval_token):
        amount = Decimal(str(amount))
        currency = currency.lower()
        self.audit.record("stripe_test_transfer_requested", actor=actor,
                          destination=destination_id, amount=str(amount), currency=currency)
        if actor != "agent":
            raise StripeSandboxError("Only the designated agent identity may request transfers")
        if destination_id not in self._allowed_destinations():
            raise StripeSandboxError("Destination is not on the explicit test-account allowlist")
        if amount <= 0 or amount.quantize(Decimal("0.01")) != amount:
            raise StripeSandboxError("Amount must be positive with at most two decimals")

        # Validate test-mode configuration before consuming a one-time approval.
        client = self._client()
        if not self.approvals.consume(approval_token, source_id, destination_id,
                                      amount, currency, "transfer"):
            self.audit.record("stripe_test_transfer_denied", reason="invalid_approval")
            raise StripeSandboxError("Valid single-use independent approval required")

        result = client.Transfer.create(
            amount=int(amount * 100), currency=currency, destination=destination_id,
            idempotency_key=secrets.token_urlsafe(24),
        )
        transfer_id = result["id"] if isinstance(result, dict) else result.id
        self.audit.record("stripe_test_transfer_created", transfer_id=transfer_id,
                          destination=destination_id, amount=str(amount), currency=currency)
        return transfer_id
