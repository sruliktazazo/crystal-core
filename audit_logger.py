"""Append-only in-memory audit events for the test harness."""
from datetime import datetime, timezone


class AuditLogger:
    def __init__(self) -> None:
        self.events = []

    def record(self, event: str, **fields) -> None:
        self.events.append({"timestamp": datetime.now(timezone.utc).isoformat(),
                            "event": event, **fields})
