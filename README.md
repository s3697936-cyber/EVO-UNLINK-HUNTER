# EVØ UNLINK HUNTER

Local-first toolkit for authorized Android account-link security assessments.

This is an evidence and analysis workbench. It does not implement authentication bypasses, credential extraction, token theft, session hijacking, or automated changes to production account links.

## Documentation

- **[Complete cross-platform user guide](docs/USER_GUIDE.md)** — Windows 10/11 (PowerShell and CMD), Kali, Ubuntu/Debian, macOS, physical Android, Android Emulator, setup, troubleshooting, and evidence handling.
- [Platform-specific setup](docs/PLATFORMS.md)
- [CODM Global test plan](docs/TEST_PLAN_CODM_GLOBAL.md)
- [Safety boundaries](docs/SAFETY.md)

## Capabilities
- Validate a test-only scope before analysis.
- Inventory APK archive contents and calculate SHA-256 hashes without modifying the APK; enforce entry-count, uncompressed-size, and compression-ratio limits.
- Run JADX locally for static APK decompilation into a new output directory (the APK is not executed or modified).
- Analyze decoded JADX output: package/version metadata, declared permissions, app components, exported flags, intent-filter presence, and a bounded source/class inventory.
- Summarize HAR traffic offline using exact hostname allowlists; output includes request metadata only and omits header, cookie, query-secret, and body values.
- Discover Android devices/emulators through read-only ADB commands, recording Android build metadata without retaining raw device serials.
- Optionally check whether a specified Android package is installed and record its version metadata.
- Export only CODM Global's installed base/split APK files from one explicitly selected device; hash each copied APK and refuse to overwrite an existing output directory.
- Record timestamped observations.
- Follow an advanced account-link security test matrix covering ownership, state transitions, replay resistance, concurrency, isolation, recovery, and auditability.
- Build a SHA-256 evidence manifest.
- Record operator-declared server evidence separately from independently verified state. This tool does not independently validate a server-side unlink.

## Target profile
- Edition: Call of Duty: Mobile Global
- Android package: \`com.activision.callofduty.shooter\`
- Environments: physical Android + Android Emulator
- Account: tester-controlled authorized test account, represented by an alias only

Start from \`config/codm-global-test.example.json\` and follow \`docs/TEST_PLAN_CODM_GLOBAL.md\`. Do not commit the completed private scope file, APKs, decompilation output, evidence, reports, or authorization details.

## Requirements
- Python 3.11+
- Optional Android SDK Platform Tools (adb) for device inventory and scoped APK export.
- Optional JADX on PATH for static decompilation.

## Static analysis interpretation

The \`analyze-jadx\` command accepts a completed JADX output directory and reads only its decoded textual manifest and Java source files. It does not execute app code, inspect local credential/session stores, or extract secrets. Exported components and permissions are review leads only; they are not vulnerabilities by themselves. Binary Android XML that has not been decoded is not supported by this command.

## Local diagnostics

Run \`evo-unlink doctor\` to check the Python runtime and whether ADB/JADX are available on PATH. This does not connect to an Android device.

## Quick start
1. Create a virtual environment and install: \`python -m pip install -e ".[dev]"\`
2. Copy \`config/codm-global-test.example.json\` to \`scope.json\`, then edit its private authorization reference and test-account alias.
3. Run: \`evo-unlink doctor\`
4. Run: \`evo-unlink validate-scope scope.json\`
5. Discover devices: \`evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/android-devices.json\`
6. Export CODM Global APK splits from one selected device: \`evo-unlink adb-export-codm-global --serial YOUR_ADB_SERIAL --out-dir analysis/codm-global-apks\`
7. Inventory each exported APK with \`apk-inventory\`, then decompile the base APK with \`jadx-decompile\`.
8. Analyze completed JADX output: \`evo-unlink analyze-jadx analysis/jadx --out evidence/static-analysis.json\`.
9. Record observations with the \`observe\` command.
10. Hash the evidence directory with \`hash-evidence\`.
11. Generate JSON or HTML using the \`report\` command.

Windows users can create a venv with \`py -m venv .venv\` and activate \`.venv\\Scripts\\Activate.ps1\`.

## Interpretation rule

Logout, cache clearing, UI changes, or a missing button are not proof of unlinking. A positive result requires independent, authorized server-side evidence. If unavailable, record unknown. A manually declared evidence source is not independently verified by this tool.

## Platforms

The Python core is cross-platform: Linux/Kali and Windows. ADB can communicate with physical Android devices and emulators after the user approves debugging. Device discovery, package metadata, and APK export are read-only from the device. See \`docs/PLATFORMS.md\` and \`docs/TEST_PLAN_CODM_GLOBAL.md\`.

## Status

The repository contains analysis, acquisition, and evidence tooling for the selected CODM Global Android package. It does not contain a CODM-specific server API integration or an unlink operation; no public documented unlink API is assumed. It does not claim unlinking is technically possible.

## Security

Use only test accounts you control and assets explicitly in scope. Never commit APKs, JADX output, HAR/PCAP captures, secrets, evidence, or reports. See \`docs/SAFETY.md\` and \`docs/ARCHITECTURE.md\`.
