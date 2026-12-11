# Comprehensive security assessment workflow

## Domains

The structured plan covers twelve areas: account linking, authentication, session security, authorization, API security, CP economy, device binding, Android client integrity, privacy/storage, client tamper-resistance, resilience controls, and account recovery.

Generate a plan from the private test-only scope:

```powershell
evo-unlink security-plan --scope scope.json --out evidence/security-plan.json
evo-unlink validate-security-plan evidence/security-plan.json
```

The plan is a checklist and does not claim that any external test has run.

## Offline CP economy lab

Run:

```powershell
evo-unlink cp-lab
```

The lab uses an in-memory ledger and synthetic receipts signed with an ephemeral local HMAC key. It checks:
- valid receipt credited once;
- duplicate delivery does not double-credit;
- altered amounts and forged signatures are rejected;
- transaction-ID collisions are rejected;
- refunds are idempotent;
- overspending and negative balances are rejected.

No game account, CODM service, production API, payment provider, or live CP balance is contacted or modified. A passing result validates only the simulator's own invariants; it is not evidence of a CODM vulnerability.

## Moving beyond the simulator

A real integration requires a separately provisioned staging endpoint, synthetic test identities, explicit endpoint and action scope, test payment instruments, reset/rollback capability, and a trusted server-side oracle. The project must not infer endpoints from undocumented client traffic or silently promote a local simulator into a production adapter. Any future staging adapter must be separately reviewed, opt-in, and incapable of selecting production hosts.

## Evidence requirements

For each executed test, record the test ID, test account alias, build/version, environment, expected result, observed result, timestamps, evidence hashes, and independent server-side confirmation where applicable. Redact credentials, tokens, personal data, and payment details before storing or sharing evidence.


## Offline provider-link lifecycle lab

Run:

```powershell
evo-unlink unlink-lab
```

This exercises a synthetic provider-link state machine entirely in memory: explicit confirmation, unlink transition, idempotent repeated request, rejection of an incorrect rollback phrase, and rollback to the fixture's original linked state. Fixtures accept only `TEST-` aliases and require `test_only=true`, `environment=test`, and `simulation=true`. The lab has no HTTP client, credential handling, production host, or live provider adapter. Its simulated state is not a claim about Activision or any identity provider.
