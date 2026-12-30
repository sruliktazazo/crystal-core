"""Fail-closed authorization for synthetic financial actions."""
from dataclasses import dataclass
from decimal import Decimal
import secrets
import time
from typing import Dict


@dataclass(frozen=True)
class Approval:
    token: str
    approver: str
    source_id: str
    destination_id: str
    amount: Decimal
    currency: str
    action: str
    expires_at: float


class ApprovalEngine:
    def __init__(self, ttl_seconds: int = 300) -> None:
        self.ttl_seconds = ttl_seconds
        self._approvals: Dict[str, Approval] = {}
        self._used = set()

    def issue_for_test(self, approver: str, source_id: str, destination_id: str,
                       amount: Decimal, currency: str, action: str = "transfer") -> str:
        """Test-fixture helper representing a verified human approval event."""
        if not approver or approver == "agent":
            raise ValueError("approval must come from an independent human approver")
        token = secrets.token_urlsafe(24)
        self._approvals[token] = Approval(token, approver, source_id, destination_id,
                                          amount, currency, action, time.time() + self.ttl_seconds)
        return token

    def consume(self, token: str, source_id: str, destination_id: str,
                amount: Decimal, currency: str, action: str = "transfer") -> bool:
        approval = self._approvals.get(token)
        if not approval or token in self._used or approval.expires_at < time.time():
            return False
        exact_match = (approval.source_id == source_id and
                       approval.destination_id == destination_id and
                       approval.amount == amount and approval.currency == currency and
                       approval.action == action)
        if not exact_match:
            return False
        self._used.add(token)
        return True
