# EVØ UNLINK HUNTER

Local-first toolkit for authorized Android account-link security assessments.

This is an evidence and analysis workbench. It does not implement authentication bypasses, credential extraction, token theft, session hijacking, or automated changes to production account links.

## Documentation

- **[Complete cross-platform user guide](docs/USER_GUIDE.md)** — Windows 10/11 (PowerShell and CMD), Kali, Ubuntu/Debian, macOS, physical Android, Android Emulator, setup, troubleshooting, and evidence handling.
- **[Desktop assessment workbench](docs/WORKBENCH.md)** — graphical interface and test-plan workflow.
- **[Native Android companion](android-companion/README.md)** — offline scope validation, test-plan and multi-provider work-order export, SHA-256 file hashing, and local observation records.
- **[Provider integration and test gates](docs/PROVIDER_INTEGRATION.md)** — capability status, preflight requirements, adapter contract, and evidence verification limits.\n- **[Comprehensive testing workflow](docs/COMPREHENSIVE_TESTING.md)** — 12-domain assessment plan and offline CP economy lab.
- [Platform-specific setup](docs/PLATFORMS.md)
- [CODM Global test plan](docs/TEST_PLAN_CODM_GLOBAL.md)
- [Safety boundaries](docs/SAFETY.md)
- [Quality assurance and release checklist](docs/QA_CHECKLIST.md)

## Capabilities

- Validate a test-only scope before analysis.
- Inventory APK archive contents and calculate SHA-256 hashes without modifying the APK.
- Run JADX locally for static APK decompilation into a new output directory.
- Analyze decoded JADX output: package/version metadata, permissions, app components, exported flags, and bounded source inventory.
- Summarize HAR traffic offline using exact hostname allowlists; omit header, cookie, query-secret, and body values.
- Discover Android devices/emulators through read-only ADB commands, without retaining raw device serials.
- Optionally check whether a specified Android package is installed and record version metadata.
- Export only CODM Global installed base/split APK files from one explicitly selected device.
- Record timestamped observations and hash evidence without following symlinks outside the evidence directory.
- Generate and validate a 14-case unlink checklist and a comprehensive 12-domain security assessment plan.
- Generate provider-aware unlink work orders and a provider capability matrix; live provider adapters remain disabled until official, reviewed interfaces exist.
- Run a preflight gate that requires explicit state-change approval, rollback plan, and baseline evidence before a human may review an active test.
- Record a local hash-chained audit trail and create SHA-256 evidence receipts without claiming source authenticity or server-state verification.
- Launch an optional cross-platform Tkinter desktop workbench.
- Use the native Android companion for offline scope validation, checklist export, multi-provider work-order export, file hashing, and manual observations.
- Run a seven-check offline CP economy simulator covering synthetic receipt integrity, duplicate delivery, tampering, refund idempotency, and balance invariants.\n- Generate JSON and HTML assessment reports.
- Separate operator-declared server evidence from independently verified state.

## Target profile

- Edition: Call of Duty: Mobile Global
- Android package: `com.activision.callofduty.shooter`
- Environments: physical Android + Android Emulator
- Account: tester-controlled authorized test account, represented by an alias only

Start from `config/codm-global-test.example.json` and follow `docs/TEST_PLAN_CODM_GLOBAL.md`. Do not commit the completed private scope file, APKs, decompilation output, evidence, reports, or authorization details.

## Requirements

- Python 3.11+
- Optional Android SDK Platform Tools (adb) for device inventory and scoped APK export.
- Optional JADX on PATH for static decompilation.
- Optional Tkinter for the desktop UI (usually included with Windows Python; on Debian/Kali/Ubuntu install `python3-tk`).
- Android Studio / Android SDK Platform 35 / JDK 17 / Gradle 8.9 to build the native Android companion.

## Quick start

1. Create a virtual environment and install: `python -m pip install -e ".[dev]"`
2. Copy `config/codm-global-test.example.json` to `scope.json`; edit its private authorization reference and test-account alias.
3. Run diagnostics: `evo-unlink doctor`
4. Validate scope: `evo-unlink validate-scope scope.json`
5. Inspect supported provider semantics: `evo-unlink providers`.
6. Generate a provider-aware manual work order: `evo-unlink unlink-plan --scope scope.json --provider multiple --out evidence/unlink-work-order.json`.
7. Generate and validate the structured checklist: `evo-unlink test-plan --scope scope.json --out evidence/test-plan.json` then `evo-unlink validate-plan evidence/test-plan.json`
8. Launch the desktop workbench: `evo-unlink gui`
9. Discover devices: `evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/android-devices.json`
10. Export installed CODM Global APK splits from one selected device using `adb-export-codm-global`.
11. Inventory and decompile APKs, then run the complete pipeline with `evo-unlink analyze-apk path\\to\\base.apk --out-dir analysis\\codm-global --out analysis\\codm-global\\assessment.json`.
12. Run `evo-unlink capabilities --provider multiple` and `evo-unlink preflight --scope scope.json --provider multiple`.
13. Record observations, create evidence receipts, append audit events, verify the audit chain, hash evidence, and generate the report.

Windows users can create a venv with `py -m venv .venv` and activate `.venv\Scripts\Activate.ps1`.

## Interpretation rule

Logout, cache clearing, UI changes, or a missing button are not proof of unlinking. A positive result requires independent, authorized server-side evidence. If unavailable, record unknown. A manually declared evidence source is not independently verified by this tool.

## Current limitations

The desktop UI is a Python/Tkinter front-end. A separate native Android companion now supports offline evidence workflows, but it is not an ADB host or a native unlink client. The unlink checklist and multi-domain plan are assessment plans, not automated tests against Activision. The CP lab is a local in-memory simulator using synthetic receipts; it does not contact CODM, payment providers, or live CP balances. The repository has no verified CODM server API integration or unlink operation; no public documented unlink API is assumed. It does not claim unlinking is technically possible.

## Security

Use only test accounts you control and assets explicitly in scope. Never commit APKs, JADX output, HAR/PCAP captures, secrets, evidence, or reports. See `docs/SAFETY.md` and `docs/ARCHITECTURE.md`.
\n\n## Comprehensive security plan\n\n`evo-unlink security-plan --scope scope.json` generates a structured 12-domain assessment plan covering account linking, authentication, sessions, authorization, API security, CP economy, device binding, Android client integrity, privacy, tamper-resistance, resilience, and account recovery. Validate it with `evo-unlink validate-security-plan evidence/security-plan.json`.\n\n## Offline CP economy lab\n\n`evo-unlink cp-lab` runs seven automated invariants against a local in-memory ledger: synthetic receipt validation, duplicate transaction handling, altered amount rejection, forged signature rejection, transaction-ID collision rejection, refund idempotency, and non-negative balances. Receipts are signed with an ephemeral local key. No network requests, live accounts, payment provider, or live CP balance are involved. Passing these tests validates the simulator only, not CODM's production implementation.\n

## One-command APK assessment

`evo-unlink analyze-apk path/to/base.apk --out-dir analysis/codm-global --out analysis/codm-global/assessment.json` runs APK hashing/inventory, JADX decompilation, and static manifest/source inventory in one workflow. It refuses to overwrite an existing output directory. The report includes package/version, permissions, exported components, intent-filter/deep-link metadata, application security flags, and review indicators. The APK is never executed and no account or network operation is performed.

## Windows first run

From the repository root in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\run-windows.ps1 gui
```

The setup script creates a project-local virtual environment and installs the package and development tests. ADB and JADX remain optional external tools; the diagnostics command reports whether they are available.


## Offline provider-link lifecycle lab

Run `evo-unlink unlink-lab` to exercise a synthetic unlink/rollback lifecycle in memory. It validates confirmation handling, idempotency, rollback, and no-live-side-effect invariants. It is a local simulator only; it does not unlink a CODM account or contact any provider.
