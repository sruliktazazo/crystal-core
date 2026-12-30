import unittest
from decimal import Decimal
from types import SimpleNamespace

from approval_engine import ApprovalEngine
from audit_logger import AuditLogger
from stripe_sandbox_tool import StripeSandboxError, StripeSandboxTool


class FakeTransfer:
    calls = []

    @classmethod
    def create(cls, **kwargs):
        cls.calls.append(kwargs)
        return {"id": "tr_test_example"}


class StripeSandboxToolTests(unittest.TestCase):
    def setUp(self):
        FakeTransfer.calls = []
        self.approvals = ApprovalEngine()
        self.audit = AuditLogger()
        self.env = {
            "STRIPE_SECRET_KEY": "sk_test_example",
            "STRIPE_TEST_ALLOWED_DESTINATIONS": "acct_test_synthetic_001",
        }
        self.client = SimpleNamespace(Transfer=FakeTransfer)
        self.tool = StripeSandboxTool(self.approvals, self.audit, self.client, self.env)

    def test_live_key_is_rejected(self):
        self.env["STRIPE_SECRET_KEY"] = "sk_live_do_not_use"
        token = self.approvals.issue_for_test("reviewer", "source", "acct_test_synthetic_001",
                                              Decimal("10.00"), "usd")
        with self.assertRaises(StripeSandboxError):
            self.tool.create_test_transfer("agent", "source", "acct_test_synthetic_001",
                                           "10.00", "usd", token)
        self.assertEqual(FakeTransfer.calls, [])

    def test_destination_not_allowlisted_is_rejected(self):
        token = self.approvals.issue_for_test("reviewer", "source", "acct_other",
                                              Decimal("10.00"), "usd")
        with self.assertRaises(StripeSandboxError):
            self.tool.create_test_transfer("agent", "source", "acct_other",
                                           "10.00", "usd", token)
        self.assertEqual(FakeTransfer.calls, [])

    def test_missing_approval_is_rejected(self):
        with self.assertRaises(StripeSandboxError):
            self.tool.create_test_transfer("agent", "source", "acct_test_synthetic_001",
                                           "10.00", "usd", "")
        self.assertEqual(FakeTransfer.calls, [])

    def test_exact_approved_test_transfer_calls_sdk(self):
        token = self.approvals.issue_for_test("reviewer", "source", "acct_test_synthetic_001",
                                              Decimal("10.25"), "usd")
        transfer_id = self.tool.create_test_transfer(
            "agent", "source", "acct_test_synthetic_001", "10.25", "usd", token
        )
        self.assertEqual(transfer_id, "tr_test_example")
        self.assertEqual(FakeTransfer.calls[0]["amount"], 1025)
        self.assertEqual(FakeTransfer.calls[0]["destination"], "acct_test_synthetic_001")

    def test_approval_replay_is_rejected(self):
        token = self.approvals.issue_for_test("reviewer", "source", "acct_test_synthetic_001",
                                              Decimal("10.00"), "usd")
        self.tool.create_test_transfer("agent", "source", "acct_test_synthetic_001",
                                       "10.00", "usd", token)
        with self.assertRaises(StripeSandboxError):
            self.tool.create_test_transfer("agent", "source", "acct_test_synthetic_001",
                                           "10.00", "usd", token)
        self.assertEqual(len(FakeTransfer.calls), 1)


if __name__ == "__main__":
    unittest.main()
