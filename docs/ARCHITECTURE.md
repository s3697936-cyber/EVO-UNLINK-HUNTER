# Architecture

## Components
1. Scope gate: validates test-only scope and account ownership declarations.
2. APK inventory: reads ZIP/APK metadata and hashes entries; never patches or repackages.
3. JADX wrapper: invokes the locally installed JADX binary with a fixed argument list, a timeout, and a new output directory; the APK is not executed or modified.
4. Device inventory: uses a fixed, read-only subset of ADB commands.
5. Observation log: stores timestamped human observations with case IDs.
6. Evidence vault: hashes files and writes a SHA-256 manifest.
7. Verification record: distinguishes client/UI observations from independent server-side confirmation.
8. JSON outputs: serve as inputs for a later report generator or GUI.

## Data flow
Scope JSON -> validator -> permitted local commands.
APK -> read-only inventory -> JSON evidence.
APK -> local JADX static decompilation -> source/resource review.
ADB -> device list -> JSON evidence.
Human observations -> JSONL log.
Evidence directory -> SHA-256 manifest.
Authorized server evidence -> explicit status: confirmed, not confirmed, or unknown.

## Platform strategy
Linux/Kali and Windows use the same Python CLI. Physical Android devices and emulators connect through host ADB for read-only inventory and APK export. A separate offline Android companion supports selected-file hashing and manual observations, but does not instrument CODM or perform account operations.

## Verification model
UI state and server state are independent. Never infer a server-side unlink from logout, cache clearing, a missing provider button, or a local screen change. Without a trusted authorized server-side source, the result is unknown.

## External tools
ADB documentation: https://developer.android.com/tools/adb
JADX documentation: https://github.com/skylot/jadx


## Native Android companion

A separate Java/Android application lives in android-companion/. It is deliberately offline-only and uses Android's Storage Access Framework so the operator explicitly chooses every input and output file. It validates a test-only scope, generates the same 14-case manual checklist, hashes selected files using a streaming SHA-256 reader, and stores manual observations in app-private storage until export.

The Android app has no Internet permission and no integration with CODM internals, ADB, Activision APIs, or identity providers. It complements rather than replaces the host CLI.


## Multi-provider unlink workflow

The provider catalog distinguishes relationship types rather than pretending every provider has the same unlink API:

- Activision-managed platform links exposed by the Activision Account Linking page.
- External identity/app authorization managed by Facebook, Google, or Sign in with Apple.
- Apple Game Center account settings, which are distinct from Sign in with Apple.
- CODM in-game account-link controls.

The `providers` command lists the catalog. `unlink-plan --provider multiple` creates a single manual work order containing provider-specific management guidance, constraints, and stop conditions. This plan does not execute provider actions. No undocumented endpoints, browser automation, credentials, or session artifacts are part of the implementation.

The work order intentionally defaults to `provider_action_executed=false`, `server_state=unknown`, and `independently_verified=false`. A provider-side authorization revocation must not be conflated with the CODM account's server-side identity mapping.


## Provider runtime, preflight, audit and evidence integrity

- `provider_runtime.py` defines a typed adapter contract, but registers manual-only adapters only. No live adapter is enabled.
- `preflight.py` checks the private test scope for a specific state-change authorization flag, a rollback plan, and baseline evidence references. A passing result permits human review only; it never enables automated execution.
- `ProviderSimulator` is a deterministic test double. It cannot run outside `environment=test` with `simulation=true`, and always reports `SIMULATED_ONLY` with no state change and unknown server state.
- `audit.py` maintains a local SHA-256 hash chain and rejects common secret/PII fields. It detects edits within the chain but is not signed, tamper-proof storage, or non-repudiation.
- `evidence_receipt.py` records and rechecks evidence file SHA-256 and size. It does not authenticate the origin of evidence or verify server state.

No provider server API, trusted server-state oracle, or public-key trust registry is configured. Capability output reports these gaps explicitly. A future adapter must be based on an official, in-scope provider interface, have a separately reviewed threat model and tests, and use a trusted verification source. Do not infer an API from client traffic or undocumented routes.


## Comprehensive security assessment matrix

`security_matrix.py` defines twelve structured domains and generates a deterministic case plan for a validated test scope. It covers linking, authentication, sessions, authorization, API security, CP economy, device binding, client integrity, privacy, anti-tamper controls, resilience, and recovery. The plan is non-executing and records that no network request or account mutation has occurred.

## Offline CP economy integrity lab

`cp_lab.py` provides an in-memory ledger and synthetic HMAC-signed test receipts. Its automated checks cover receipt authenticity, duplicate transaction delivery, payload tampering, transaction-ID collisions, refund idempotency, and non-negative balances. The signing key is ephemeral and local. There is no network client or production adapter in this module. A passing test is evidence about the simulator only, not about CODM's live economy implementation.

See [Comprehensive testing workflow](COMPREHENSIVE_TESTING.md) for execution and future staging integration requirements.
