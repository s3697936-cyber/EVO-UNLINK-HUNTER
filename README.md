# EVØ UNLINK HUNTER

Local-first toolkit for authorized Android account-link security assessments.

This is an evidence and analysis workbench. It does not implement authentication bypasses, credential extraction, token theft, session hijacking, or automated changes to production account links.

## Capabilities
- Validate a test-only scope before analysis.
- Inventory APK archive contents and calculate SHA-256 hashes without modifying the APK; enforce entry-count, uncompressed-size, and compression-ratio limits.
- Run JADX locally for static APK decompilation into a new output directory (the APK is not executed or modified).
- Analyze decoded JADX output: package/version metadata, declared permissions, app components, exported flags, intent-filter presence, and a bounded source/class inventory.
- Discover Android devices/emulators through read-only ADB commands, recording Android build metadata without retaining raw device serials.
- Optionally check whether a specified Android package is installed and record its version metadata.
- Record timestamped observations.
- Build a SHA-256 evidence manifest.
- Record operator-declared server evidence separately from independently verified state. This tool does not independently validate a server-side unlink.

## Requirements
- Python 3.11+
- Optional Android SDK Platform Tools (adb) for device inventory.
- Optional JADX on PATH for static decompilation.

## Static analysis interpretation

The `analyze-jadx` command accepts a completed JADX output directory and reads only its decoded textual manifest and Java source files. It does not execute app code, inspect local credential/session stores, or extract secrets. Exported components and permissions are review leads only; they are not vulnerabilities by themselves. Binary Android XML that has not been decoded is not supported by this command.

## Local diagnostics

Run `evo-unlink doctor` to check the Python runtime and whether ADB/JADX are available on PATH. This does not connect to an Android device.

## Quick start
1. Create a virtual environment and install: `python -m pip install -e ".[dev]"`
2. Copy `config/scope.example.json` to `scope.json` and edit its test-account aliases and scoped assets.
3. Run: `evo-unlink doctor` to check local prerequisites.
4. Run: `evo-unlink validate-scope scope.json`
5. Run: `evo-unlink apk-inventory /path/to/test.apk --out evidence/apk-inventory.json`
6. Run static decompilation: `evo-unlink jadx-decompile /path/to/test.apk --out-dir analysis/jadx`
7. Analyze completed JADX output: `evo-unlink analyze-jadx analysis/jadx --out evidence/static-analysis.json`.
8. Discover Android devices: `evo-unlink adb-devices --out evidence/adb-devices.json`
9. Optionally inspect installed CODM package metadata: `evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/codm-package.json`
10. Record observations with the `observe` command.
11. Hash the evidence directory with `hash-evidence`.
12. Generate JSON: `evo-unlink report --scope scope.json --observations evidence/observations.jsonl --verification evidence/verification.json`. For a browser-viewable HTML report, add `--format html --out reports/assessment.html`.

Windows users can create a venv with `py -m venv .venv` and activate `.venv\Scripts\Activate.ps1`.

## Interpretation rule
Logout, cache clearing, UI changes, or a missing button are not proof of unlinking. A positive result requires independent, authorized server-side evidence. If unavailable, record unknown. A manually declared evidence source is not independently verified by this tool.

## Platforms
The Python core is cross-platform: Linux/Kali, Windows, and macOS. ADB can communicate with physical Android devices and emulators after the user approves debugging. Device discovery and metadata queries are read-only. See `docs/PLATFORMS.md` for setup instructions.

## Status
This is an initial assessment foundation. It does not contain a COD Mobile-specific server API integration; no public documented unlink API is assumed. It does not claim unlinking is technically possible.

## Security
Use only test accounts you control and assets explicitly in scope. Never commit APKs, HAR/PCAP captures, secrets, evidence, or reports. See `docs/SAFETY.md` and `docs/ARCHITECTURE.md`.
