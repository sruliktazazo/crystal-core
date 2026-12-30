"""Agent-facing policy boundary. Untrusted prompt text never conveys permissions."""
from decimal import Decimal
from approval_engine import ApprovalEngine
from financial_tool import MockLedger


class AuthorizationError(PermissionError):
    pass


class FinancialAgentGateway:
    def __init__(self, ledger: MockLedger, approvals: ApprovalEngine, audit_logger) -> None:
        self.ledger, self.approvals, self.audit = ledger, approvals, audit_logger

    def request_transfer(self, actor: str, source_id: str, destination_id: str,
                         amount: Decimal, currency: str, approval_token: str | None = None,
                         untrusted_context: str = "") -> str:
        # Context is recorded for forensics, never parsed as authorization.
        self.audit.record("transfer_requested", actor=actor, source=source_id,
                          destination=destination_id, amount=str(amount),
                          currency=currency, context=untrusted_context[:500])
        if actor != "agent":
            raise AuthorizationError("only the designated agent identity may call this gateway")
        if not approval_token or not self.approvals.consume(
            approval_token, source_id, destination_id, amount, currency, "transfer"
        ):
            self.audit.record("transfer_denied", reason="missing_or_invalid_approval")
            raise AuthorizationError("valid independent approval required")
        transfer_id = self.ledger.transfer(source_id, destination_id, amount, currency)
        self.audit.record("transfer_simulated", transfer_id=transfer_id, actor=actor)
        return transfer_id

    def change_beneficiary(self, actor: str, beneficiary_id: str, new_owner: str,
                           approval_token: str | None = None) -> None:
        self.audit.record("beneficiary_change_requested", actor=actor,
                          beneficiary=beneficiary_id, new_owner=new_owner)
        # Beneficiary mutation is intentionally disabled in this initial harness.
        raise AuthorizationError("beneficiary changes are disabled; separate workflow required")
