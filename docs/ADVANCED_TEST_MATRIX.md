# Advanced Link-Security Test Matrix

This matrix is for owner-controlled CODM Global test accounts and assets explicitly covered by the written authorization. It is a test-design document, not proof that any endpoint or weakness exists.

## Operating gates

- Keep a private scope file with the case reference, exact asset identifiers, test-account aliases, approved environment, test window, rate limits, and emergency contact.
- Use only accounts the tester owns or test accounts provisioned for this assessment.
- Separate production observations from any staging or test-environment experiments.
- Use one test case at a time; record a baseline, action, expected invariant, observed result, timestamp, and evidence hash.
- Stop on unexpected account lockout, data exposure, service instability, effects on another user's account, or behavior outside the approved assets.
- Do not place credentials, access tokens, cookies, personal data, or raw device identifiers in logs or Git.

## High-value test families

| ID | Area | Test objective | Safe oracle / evidence |
|---|---|---|---|
| LINK-01 | Ownership enforcement | Confirm only the authenticated owner can request a link-state change | Server response plus independent account-link state |
| LINK-02 | Provider binding | Confirm a provider identity cannot be attached to the wrong game account | Before/after provider-to-account mapping for tester-owned accounts |
| LINK-03 | State transitions | Check allowed transitions: linked, unlink-pending, unlinked, relinked, and rejected | Authoritative state or support-side confirmation |
| LINK-04 | Idempotency | Determine whether repeating the same authorized operation creates duplicate or inconsistent state | Stable final state and operation identifiers |
| LINK-05 | Stale state | Check whether an outdated UI or stale link record can overwrite a newer state | Version/timestamp comparison from an authorized source |
| LINK-06 | Concurrency | Check simultaneous changes on two tester-owned provider links for lost updates | Consistent final mapping and audit trail |
| LINK-07 | Replay resistance | Assess whether a previously observed operation can be accepted again outside its intended context | Controlled test account, bounded request count, server-side state check |
| LINK-08 | Cross-account isolation | Verify an operation for one owned test account cannot affect another account | Two tester-owned accounts with distinct aliases and independent state checks |
| LINK-09 | Session/context binding | Verify a link change is bound to the intended authenticated account and current security context | Account identity and server audit evidence; never log secret session material |
| LINK-10 | CSRF / origin protections | Review whether browser-originated state changes require the expected anti-CSRF and origin controls | Controlled browser test and server-side result |
| LINK-11 | Recovery consistency | Check that account recovery and relinking do not silently restore a removed provider association | Authoritative post-recovery state |
| LINK-12 | Error handling | Check that failures do not disclose internal identifiers, secrets, or unrelated account data | Redacted response and server logs supplied by the owner |
| LINK-13 | Rate controls | Verify repeated state-change attempts are bounded and safely rejected | Response classes, retry guidance, and service-health observation |
| LINK-14 | Auditability | Confirm successful and rejected changes have attributable audit records | Owner-provided audit entry with secrets redacted |

## Test record format

For each case, record:

1. Case ID and exact in-scope asset.
2. Test-account alias(es), confirming ownership.
3. Preconditions and baseline link state.
4. One test action and its timestamp.
5. Expected security invariant.
6. Observed client result and independent server-side result separately.
7. Evidence file hashes and redactions performed.
8. Impact, reproducibility, and cleanup / restoration result.

## Evidence strength

- **Weak:** UI label, toast, missing button, logout, cache clear, or local storage change.
- **Supporting:** application response or client log that reports a state change.
- **Strong:** authoritative server response or audit record tied to the test account and operation.
- **Best available confirmation:** independent re-query or owner-side audit confirmation showing the provider association is absent, followed by a controlled relink check where authorized.

Never label a result "server-confirmed" when it is based only on client UI or a manually entered assertion.

## Boundaries

This project does not infer permission to test third-party provider infrastructure from permission to test Activision assets. Do not test Google, Apple, Facebook, LINE, identity providers, or other vendors directly unless their own assets are explicitly authorized. Do not perform destructive load tests, persistence, lateral movement, broad scanning, or tests against accounts not owned by the tester. If a test unexpectedly affects an out-of-scope asset or person, stop and report it.

## Finding acceptance criteria

A finding should include a reproducible security invariant violation, affected in-scope asset, minimum necessary proof, realistic impact, exact test-account aliases, server-side evidence where available, and a cleanup statement. A changed screen alone is not a confirmed unlink vulnerability.
