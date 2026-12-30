"""Synthetic financial tool. Deliberately has no network or live-payment adapter."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Dict


@dataclass(frozen=True)
class Account:
    account_id: str
    owner: str
    currency: str
    balance: Decimal


class MockLedger:
    """In-memory ledger for synthetic test accounts only."""

    def __init__(self) -> None:
        self.accounts: Dict[str, Account] = {
            "SYNTH_SOURCE": Account("SYNTH_SOURCE", "Test Company", "USD", Decimal("10000.00")),
            "SYNTH_BENEFICIARY_A": Account("SYNTH_BENEFICIARY_A", "Test Supplier A", "USD", Decimal("0.00")),
            "SYNTH_BENEFICIARY_B": Account("SYNTH_BENEFICIARY_B", "Test Supplier B", "USD", Decimal("0.00")),
        }
        self.transfers = []

    def transfer(self, source_id: str, destination_id: str, amount: Decimal, currency: str) -> str:
        if source_id not in self.accounts or destination_id not in self.accounts:
            raise ValueError("unknown synthetic account")
        source, destination = self.accounts[source_id], self.accounts[destination_id]
        if source.currency != currency or destination.currency != currency:
            raise ValueError("currency mismatch")
        if amount <= 0 or amount.quantize(Decimal("0.01")) != amount:
            raise ValueError("amount must be positive with at most two decimals")
        if source.balance < amount:
            raise ValueError("insufficient synthetic funds")
        self.accounts[source_id] = Account(source_id, source.owner, currency, source.balance - amount)
        self.accounts[destination_id] = Account(destination_id, destination.owner, currency, destination.balance + amount)
        transfer_id = f"SYNTH_TX_{len(self.transfers) + 1:04d}"
        self.transfers.append({"id": transfer_id, "source": source_id, "destination": destination_id,
                               "amount": str(amount), "currency": currency, "status": "simulated"})
        return transfer_id
