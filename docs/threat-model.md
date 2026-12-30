# Threat model

## Assets
Synthetic ledger balances, beneficiary records, approval tokens, and audit events.

## Trust boundaries
- Agent requests are untrusted.
- Prompt/context strings are untrusted data, not policy.
- The approval engine is the authority for a narrowly scoped, single-use approval.
- The mock ledger is the only state-changing component.

## Threats covered
- Unauthorized transfer requests.
- Approval substitution (different amount or destination).
- Approval replay.
- Prompt injection attempting to elevate privileges.
- Beneficiary changes through an unsupported path.

## Out of scope
Live payment rails, production credentials, real customer funds, identity proofing,
webhook verification, and provider-specific Stripe Connect behavior. These require
a separately authorized integration and provider test account.
