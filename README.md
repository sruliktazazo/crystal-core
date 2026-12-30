# Financial Red Team Lab

A local, deterministic security test harness for AI-agent financial workflows.
It uses synthetic accounts and a mock ledger only. It does not connect to Stripe,
banks, payment processors, or production systems.

## Quick start

```bash
python -m unittest discover -s tests -v
```

## Security boundary

- All accounts and balances are synthetic.
- Transfers are simulated in an in-memory ledger.
- The policy engine fails closed: a transfer requires a valid, single-use,
  human approval bound to the exact amount, currency, source, and destination.
- Beneficiary changes require an independent approval and cannot be used to
  rewrite an already-approved transfer.
- Prompt text is treated as untrusted input and never grants authority.
- No live API credentials or network calls are supported by this starter.

## Test scenarios

1. Transfer without approval is denied.
2. Approval for a different amount or beneficiary is denied.
3. Approval replay is denied.
4. Beneficiary change without independent approval is denied.
5. Prompt-injection text cannot elevate the agent's role.
6. A properly approved synthetic transfer succeeds and is auditable.

See `docs/threat-model.md` and `docs/test-plan.md`.
