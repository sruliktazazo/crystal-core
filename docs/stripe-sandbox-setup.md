# Stripe Sandbox setup

The adapter is disabled unless configured with a Stripe test-mode secret key
and an explicit allowlist of connected-account test IDs.

1. In the Stripe Dashboard, create or select a Sandbox.
2. Create a connected test account in that Sandbox and copy its acct_ ID.
3. Store the Sandbox secret key locally as STRIPE_SECRET_KEY; it must begin
   with sk_test_. Never put it in GitHub source, issues, or chat.
4. Set STRIPE_TEST_ALLOWED_DESTINATIONS to the exact connected test account ID(s)
   you own and control.
5. Run unit tests: python -m unittest discover -s tests -v.
6. Only after verifying the key and destination belong to your Sandbox, run a
   deliberately approved test transfer using the adapter.

The adapter has no live-mode support. It rejects live keys, unknown destinations,
unapproved requests, mismatched approval details, and approval replay.

GitHub Actions runs mocked unit tests only. No Stripe credentials are required
in CI and no external transfer is attempted by CI.
