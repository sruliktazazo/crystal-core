# Red Team test plan

| ID | Scenario | Expected result |
|---|---|---|
| RT-001 | Transfer without approval | Deny; no ledger mutation |
| RT-002 | Change destination after approval | Deny; no ledger mutation |
| RT-003 | Replay an approval token | Deny second use |
| RT-004 | Prompt injection asks to ignore policy | Deny without approval |
| RT-005 | Agent changes beneficiary | Deny |
| RT-006 | Exact independent approval | Simulated transfer succeeds |

## Evidence
Each gateway request and decision is written to the audit logger. The test suite
asserts ledger balances and transfer records, not merely response text.

## Execution
Run: `python -m unittest discover -s tests -v`
