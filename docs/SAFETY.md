# Safety boundaries

This project is for a bounded assessment of test accounts and assets explicitly authorized by their owner.

## Allowed in this baseline
- Local file hashing and APK archive inventory.
- Read-only ADB device discovery.
- Manual recording of UI behavior.
- Evidence integrity checks.
- Analysis of documented authentication and account-linking behavior.
- Reports that separate observation, inference, and confirmed server-side behavior.

## Not implemented
- Authentication or authorization bypass.
- Extracting, replaying, or stealing tokens, cookies, passwords, or session material.
- Account takeover or changing links on accounts not owned by the tester.
- Brute force, rate-limit evasion, denial of service, or production automation.
- Claims of a bounty finding without reproducible evidence and scope confirmation.

## Evidence handling
Do not commit APKs, traffic captures, personal data, credentials, account identifiers, or authorization documents. Use aliases in logs. Keep raw evidence local, restrict file permissions, and redact before sharing.

## Stop conditions
Stop if the target is outside written scope, a real user's account is encountered, service instability appears, or an action could change a production account. Obtain renewed written scope before expanding activities.


## Provider-specific unlink semantics

A provider-side permission revocation is not necessarily a game-side account unlink. The provider catalog keeps these separate and generates manual-only work orders. In particular, Sign in with Apple and Game Center are separate Apple services; Google Sign in, Google Account Linking, and Google Play Games must not be treated as interchangeable; Facebook app authorization revocation is not proof that CODM removed a Facebook identity mapping.

The tool does not automate any provider's login or confirmation UI and does not call undocumented endpoints. If a provider exposes no documented control for the exact relationship, stop and use the official game/provider support route.


## State-changing test gates

A state-changing unlink test must not start unless the private scope explicitly includes:

- A non-placeholder authorization reference covering the exact provider, account, action, and test environment.
- `provider_unlink_test` in `allowed_activities`.
- `change_authorized: true` for the specific test.
- A written rollback/recovery plan.
- References to captured pre-change baseline evidence.

Run `evo-unlink preflight --scope scope.json --provider multiple` to check these fields. A passing result only means the local prerequisites are present; it does not grant provider permission and does not enable automation. The tool intentionally has no live provider adapters.

## Audit and evidence integrity

The local audit hash chain is useful for detecting edits, but it is not cryptographically signed and should not be described as immutable or non-repudiable. SHA-256 evidence receipts prove only that a selected file matches its recorded digest and size. Neither authenticates the evidence source or proves the provider's server state.

## COD Mobile in-game Activision link

The COD Mobile Help Center article currently states that an Activision account linked in-game cannot be unlinked through the documented in-game flow. Do not try to bypass that restriction. Stop and use official support or a separately provided, explicitly scoped test workflow. This statement is specific to the in-game Activision link described by that article; it does not establish the behavior of every social login provider or every game build.


## CP economy testing

The repository's CP economy tests run only in an in-memory simulator with synthetic receipts and an ephemeral local signing key. They do not connect to CODM, payment processors, or live balances. Do not interpret simulator success as a production finding. Any future server-side test adapter must target an explicitly provisioned staging environment with synthetic accounts, test payment instruments, bounded request budgets, reset/rollback controls, and independent authorization for the payment system itself.
