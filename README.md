# EVØ UNLINK HUNTER

Local-first toolkit for authorized Android account-link security assessments.

This is an evidence and analysis workbench. It does not implement authentication bypasses, credential extraction, token theft, session hijacking, or automated changes to production account links.

## Capabilities
- Validate a test-only scope before analysis.
- Inventory APK archive contents and calculate SHA-256 hashes without modifying the APK.
- Run JADX locally for static APK decompilation into a new output directory (the APK is not executed or modified).
- Discover Android devices/emulators through read-only ADB commands.
- Record timestamped observations.
- Build a SHA-256 evidence manifest.
- Record server-side verification separately from UI/logout observations.

## Requirements
- Python 3.11+
- Optional Android SDK Platform Tools (adb) for device inventory.
- Optional JADX on PATH for static decompilation.

## Quick start
1. Create a virtual environment and install: `python -m pip install -e ".[dev]"`
2. Copy `config/scope.example.json` to `scope.json` and edit its test-account aliases and scoped assets.
3. Run: `evo-unlink validate-scope scope.json`
4. Run: `evo-unlink apk-inventory /path/to/test.apk --out evidence/apk-inventory.json`
5. Run static decompilation: `evo-unlink jadx-decompile /path/to/test.apk --out-dir analysis/jadx`
6. Run: `evo-unlink adb-devices --out evidence/adb-devices.json`
7. Record observations with the `observe` command.
8. Hash the evidence directory with `hash-evidence`.
9. Generate a report with: `evo-unlink report --scope scope.json --observations evidence/observations.jsonl --verification evidence/verification.json`.

Windows users can create a venv with `py -m venv .venv` and activate `.venv\Scripts\Activate.ps1`.

## Interpretation rule
Logout, cache clearing, UI changes, or a missing button are not proof of unlinking. A positive result requires independent, authorized server-side evidence. If unavailable, record unknown.

## Platforms
The Python core is cross-platform: Linux/Kali, Windows, and macOS. ADB can communicate with physical Android devices and emulators after the user approves debugging. Device discovery is read-only.

## Status
This is an initial assessment foundation. It does not contain a COD Mobile-specific server API integration; no public documented unlink API is assumed. It does not claim unlinking is technically possible.

## Security
Use only test accounts you control and assets explicitly in scope. Never commit APKs, HAR/PCAP captures, secrets, evidence, or reports. See `docs/SAFETY.md` and `docs/ARCHITECTURE.md`.
