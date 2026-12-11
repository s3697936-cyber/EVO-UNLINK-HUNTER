# Quality assurance and release checklist

This document separates automated checks from device- and service-dependent validation.

## Automated CI gate

The GitHub Actions workflow must pass on all four matrix targets:

- Ubuntu, Python 3.11
- Ubuntu, Python 3.12
- Windows, Python 3.11
- Windows, Python 3.12

The workflow runs bytecode compilation, pytest, Ruff's critical error checks, wheel/source distribution builds, wheel installation, and the installed CLI version command.

## Native Android build gate

The Android companion workflow must build the debug APK with JDK 17, Android SDK Platform 35, and Gradle 8.9. The resulting APK is uploaded as a workflow artifact. This proves compilation only; it does not prove device compatibility or server-side behavior.

## Required local release checks

From a clean checkout and a fresh virtual environment:

1. Install the package with development extras.
2. Run python -m compileall -q src tests.
3. Run pytest.
4. Run ruff check --select E4,E7,E9,F src tests.
5. Run python -m build.
6. Install the wheel from dist/ into a clean environment and run evo-unlink --version.
7. Run evo-unlink doctor.
8. Validate a private test scope, generate a 14-case test plan, and run validate-plan on the saved file.
9. Open the GUI in a real graphical session; verify diagnostics, invalid-scope rejection, valid-scope acceptance, ADB no-device behavior, and test-plan saving.

## Native Android device validation

Install the debug artifact on a test device. Verify scope import rejects invalid/non-test files, accepts the supplied test-only example after its private reference is filled in, creates the 14-case plan, exports a six-provider manual work order with provider_action_executed=false and server_state=unknown, hashes a selected file correctly, and saves/exports observations. Verify the app has no Internet permission and does not request CODM app-private access.

## Physical Android validation

Not covered by hosted CI. On an authorized physical Android device:

1. Confirm the device appears as device in adb devices -l.
2. Confirm adb-devices returns an alias and serial hash prefix, never the raw serial.
3. Confirm package metadata is returned only when explicitly requested.
4. If CODM Global is installed, export base/split APKs to a new directory.
5. Verify every exported APK is non-empty and the manifest SHA-256 matches a separately calculated hash.
6. Confirm no app-private data or account data is accessed and the phone's state is unchanged.

## Emulator validation

Not covered by hosted CI. Confirm ADB discovery on a supported AVD. CODM compatibility is not guaranteed; do not weaken platform integrity or anti-cheat controls to force installation or execution.

## Security and evidence checks

- Test scope validation rejects missing ownership confirmation, production environment, or unrecognized activity sets.
- HAR analysis uses exact hostname allowlists and emits no header/body/query values.
- APK and JADX analysis are read-only and bounded by archive/file size limits.
- Evidence manifests do not follow symlinks outside the evidence directory.
- HTML reports escape observation content and never claim independent server verification.
- A plan marked pass records an operator observation only; it does not establish a server-side result.

## Release blockers

Do not mark the project production-ready if any of these remain unresolved:

- A required CI matrix job fails or is still running.
- GUI workflow fails on a supported desktop OS.
- Physical ADB validation has not been performed for a release that claims physical-device readiness.
- Android Emulator compatibility is claimed without a supported test run.
- A server-side unlink capability is claimed without an approved, documented integration and independently verifiable test evidence.

## Explicit non-goals of this release

The native Android companion is an offline evidence utility only. There is no verified Activision server API integration, no automated unlink operation, and no independent server-state oracle in this repository. Those are not silently implied by passing local tests.


## Provider runtime and safety-gate validation

- `capabilities --provider multiple` lists all six providers and confirms no live adapter is registered.
- `preflight` blocks scopes missing explicit change authorization, the `provider_unlink_test` activity, rollback instructions, or baseline evidence references.
- Even a passing preflight must report `automated_execution_allowed=false` and `server_verification_available=false`.
- Provider simulator output must always be `SIMULATED_ONLY`, with no action performed and server state unknown.
- The local audit chain detects modified/deleted/reordered records and rejects common secret/PII fields.
- Evidence receipts detect file replacement but must retain `source_authenticity_verified=false` and `server_state_verified=false`.
- CODM's documented Activision in-game link is marked unsupported for unlink in the public help workflow; no client-side workaround is treated as a supported action.
