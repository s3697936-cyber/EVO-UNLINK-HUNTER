# EVØ UNLINK HUNTER — User Guide

This guide covers Windows 10/11, Kali Linux, Ubuntu/Debian, macOS, a physical Android phone, and an Android Emulator.

## 1. What the project does (and does not do)

EVØ UNLINK HUNTER is a local-first assessment and evidence tool. The current repository supports:

- Scope-file validation before an assessment.
- Read-only APK inventory and SHA-256 hashing.
- Optional local JADX decompilation and static metadata review.
- Read-only ADB device discovery and CODM Global package metadata checks.
- Export of installed CODM Global base/split APK files only.
- Offline HAR metadata summarization with hostname allowlisting and redaction.
- Human observation logs, evidence hashes, and JSON/HTML reports.

**It does not currently perform an unlink, bypass authentication, extract credentials/tokens/cookies, hijack sessions, or independently verify Activision server state.** A successful command, logout, missing button, cache clear, or UI change is not proof of server-side unlinking.

Use only accounts and assets that you own or that are explicitly included in the written authorization. Authorization for Activision-owned assets does not automatically authorize testing Google, Apple, Facebook, LINE, or another provider's infrastructure. Stop if another person's account/data appears or the service becomes unstable.

## 2. Requirements

Required:
- Python 3.11 or newer.
- Git.
- Internet access for the initial package installation.

Optional:
- Android SDK Platform-Tools (provides `adb`) for a phone or emulator.
- JADX for local APK decompilation.
- Android Studio / Android SDK Platform 35 / JDK 17 / Gradle 8.9 to build the native companion or create and run an emulator.

No paid service, cloud server, API key, or Google Drive connection is required for the current local workflow.

## 3. Get the source

Open PowerShell, Terminal, or a Linux shell and run:

```bash
git clone https://github.com/s3697936-cyber/EVO-UNLINK-HUNTER.git
cd EVO-UNLINK-HUNTER
```

If Git is not installed, install it from https://git-scm.com/downloads, reopen the terminal, and repeat.

## 4. Install Python dependencies

### Windows 10/11 — PowerShell

Install Python 3.11+ from https://www.python.org/downloads/ (enable the option to add Python to PATH if offered). Then:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\evo-unlink.exe --version
.\.venv\Scripts\python.exe -m pytest
```

This method does not require activating the environment. If you prefer activation:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, either continue using the explicit `.venv\Scripts\python.exe` commands above, or use Command Prompt activation below. Avoid changing machine-wide execution policy.

### Windows — Command Prompt (cmd.exe)

```bat
py -3 --version
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\evo-unlink.exe --version
.venv\Scripts\python.exe -m pytest
```

Optional activation in cmd.exe: `.venv\Scripts\activate.bat`.

### Kali Linux / Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
python3 --version
git clone https://github.com/s3697936-cyber/EVO-UNLINK-HUNTER.git
cd EVO-UNLINK-HUNTER
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
evo-unlink --version
pytest
```

On Kali, if the repository is already cloned, do not clone it again; just `cd` into the existing project folder.

### macOS

Install Git and Python 3.11+ (for example from https://www.python.org/downloads/), then:

```bash
python3 --version
git clone https://github.com/s3697936-cyber/EVO-UNLINK-HUNTER.git
cd EVO-UNLINK-HUNTER
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
evo-unlink --version
pytest
```

## 5. Prepare a private scope file

From the repository root:

### Windows PowerShell / cmd.exe

```powershell
Copy-Item config/codm-global-test.example.json scope.json
```

In Command Prompt use:

```bat
copy config\codm-global-test.example.json scope.json
```

### Linux / macOS

```bash
cp config/codm-global-test.example.json scope.json
```

Open `scope.json` in a text editor. Replace the placeholder `authorization_reference` with a private case/reference label that does not reveal confidential correspondence. Keep the target as CODM Global and use an alias for the test account. Do not put passwords, email addresses, player IDs, tokens, cookies, authorization letters, or personal data in this file.

The example file is intentionally restrictive. Do not add excluded activities or broaden the target just to make validation pass. Keep `scope.json` local; it is ignored by Git.

Validate and run diagnostics:

```bash
evo-unlink validate-scope scope.json
evo-unlink doctor --out evidence/doctor.json
```

On Windows, if the command is not found, use:

```powershell
.\.venv\Scripts\evo-unlink.exe validate-scope scope.json
.\.venv\Scripts\evo-unlink.exe doctor --out evidence/doctor.json
```

If validation fails, read the error and correct only missing/invalid scope fields. Do not disable the scope gate.

## 6. Optional: install ADB Platform-Tools

Download the official Platform-Tools package for your operating system:
https://developer.android.com/tools/releases/platform-tools

Extract it to a stable folder. Add that folder to PATH, or open a terminal directly inside the extracted `platform-tools` directory. Check:

```bash
adb version
adb devices -l
```

Windows: the extracted folder contains `adb.exe`; in PowerShell you may need `./adb.exe version` when the current directory is the Platform-Tools folder.

Linux: on Debian/Kali/Ubuntu, you can usually install ADB with `sudo apt install adb`.

macOS: use the official Platform-Tools download or Android Studio SDK Manager.

## 7. Connect a physical Android phone

1. Use a phone you own or are authorized to test.
2. Open Settings → About phone and tap Build number repeatedly until Developer options are enabled (menu names vary by manufacturer).
3. Open Developer options and enable USB debugging.
4. Connect the phone with a data-capable USB cable.
5. Unlock the phone and approve the RSA debugging prompt for this computer. Do not approve a computer you do not trust.
6. On the computer, run:

```bash
adb devices -l
```

The device should show as `device`, not `unauthorized`. If it says unauthorized, unlock the phone and accept the prompt. If no device appears, try another cable/USB port and install the appropriate Windows OEM USB driver if required.

Then run the tool's read-only inventory:

```bash
evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/codm-device.json
```

The tool records device metadata and a hashed/truncated serial representation; do not post raw serials publicly.

## 8. Optional: Android Emulator

1. Install Android Studio from https://developer.android.com/studio.
2. Open Device Manager and create an Android Virtual Device (AVD).
3. Start the emulator and wait for Android to finish booting.
4. Confirm it appears:

```bash
adb devices -l
```

5. Install CODM Global from its official Play Store listing only if the emulator is compatible and the game permits it.
6. Run the same read-only inventory command from section 7.

The emulator is optional. CODM may not run or may restrict operation in some virtualized environments. Do not attempt to evade anti-cheat or platform integrity checks; use a physical test phone if the emulator is unsupported.

## 9. Optional: export CODM Global APK files for static analysis

Install CODM Global from Google Play on the selected test device. List connected devices:

```bash
adb devices -l
```

Copy the exact device serial shown by ADB (do not include the word `device`). Then choose a new output directory that does not already exist:

```bash
evo-unlink adb-export-codm-global --serial YOUR_EXACT_ADB_SERIAL --out-dir analysis/codm-global-apks
```

The exporter is restricted to package `com.activision.callofduty.shooter` and copies installed base/split APK files only. It does not export app-private data, account databases, passwords, tokens, cookies, or session files. Keep the APKs private; they may contain proprietary code and are excluded from Git.

For each exported APK, use the inventory command:

```bash
evo-unlink apk-inventory analysis/codm-global-apks/BASE_APK_FILENAME.apk --out evidence/apk-inventory.json
```

Replace the example filename with the actual base APK filename in the export directory. Do not assume a fixed filename.

## 10. Optional: JADX static decompilation

Install JADX from its official project releases: https://github.com/skylot/jadx/releases and ensure `jadx` is on PATH. Then decompile the base APK into a new folder:

```bash
evo-unlink jadx-decompile analysis/codm-global-apks/BASE_APK_FILENAME.apk --out-dir analysis/jadx
evo-unlink analyze-jadx analysis/jadx --out evidence/static-analysis.json
```

Replace `BASE_APK_FILENAME.apk` with the actual base APK filename. Static findings such as exported components or permissions are leads for manual review, not vulnerabilities by themselves. Do not upload decompiled source to a public repository.

## 11. Observation, traffic metadata, and evidence

Record a manual observation (check the CLI's command help for exact arguments):

```bash
evo-unlink observe --help
evo-unlink analyze-har --help
evo-unlink hash-evidence --help
evo-unlink report --help
```

HAR files can contain credentials and session secrets. Keep the original capture local and private. Only analyze captures from assets explicitly in scope, with the exact authorized hostnames allowlisted. The HAR analyzer outputs request metadata and redacts sensitive values; never commit raw HAR/PCAP files.

Create an evidence manifest and report using the exact options shown by each command's `--help`. Keep generated evidence and reports local and redact them before any external sharing.

## 12. Generate and maintain the test plan

Validate the private scope before generating the checklist:

```bash
evo-unlink validate-scope scope.json
evo-unlink test-plan --scope scope.json --out evidence/test-plan.json
```

The plan contains 14 manual test cases. It does not execute tests or contact Activision. Validate a saved plan with `evo-unlink validate-plan evidence/test-plan.json`. After an approved manual assessment, update each case's `status`, `observed_result`, `evidence_references`, and `server_side_confirmation` fields. Keep server confirmation as `unknown` unless independent authorized server-side evidence exists. The application validates that the plan contains all 14 required unique case IDs and allowed status values.

## 13. Launch the desktop workbench

```bash
evo-unlink gui
```

The GUI provides diagnostics, strict scope validation, read-only ADB inventory, and test-plan generation. It requires a graphical desktop session. On Debian/Kali/Ubuntu, install Tk support with `sudo apt install python3-tk`. If no graphical display is available, use the CLI commands instead.

## 14. Native Android companion

The separate Android project is in the android-companion directory. It is an offline companion for field notes and evidence integrity; it does not control CODM or perform unlink actions.

Build it with Android Studio:

1. Install Android Studio, Android SDK Platform 35, JDK 17, and Gradle 8.9.
2. Open the android-companion directory as a Gradle project.
3. Sync the project and select Build → Build Bundle(s) / APK(s) → Build APK(s).
4. Install the generated debug APK on a test device.
5. Import the same private scope.json through the system document picker.
6. Generate the 14-case plan, hash files selected by you, or save manual observations locally.

The app declares no Internet permission and reads only files you explicitly select. Observation logs remain in app-private storage until you export them. It does not read CODM private app data, use ADB, or contact Activision.

The GitHub Actions workflow also builds a debug APK and uploads it as an artifact when the Android project changes. This build artifact is for testing; it is not a production-signed release.

## 15. Troubleshooting

- **`py` or `python` not found (Windows):** reinstall Python 3.11+ and enable PATH, then open a new terminal. Try `py -3 --version`.
- **`pip` missing:** run pip through the selected interpreter, e.g. `.venv\Scripts\python.exe -m pip --version` or `python -m pip --version`.
- **`evo-unlink` not found (Windows):** use `.venv\Scripts\evo-unlink.exe` as shown above.
- **PowerShell activation blocked:** use explicit interpreter paths or cmd.exe activation; do not weaken machine-wide security settings.
- **`adb` not found:** install Platform-Tools and add its folder to PATH, then reopen terminal.
- **Device unauthorized:** unlock phone and approve the USB debugging RSA prompt.
- **Multiple ADB devices:** select one exact serial with the tool's `--serial` option.
- **JADX not found:** install its official release and ensure its executable is on PATH. JADX is optional.
- **Scope validation fails:** inspect `scope.json`; preserve the test-only flag and restrictions. Never bypass validation.
- **Emulator cannot run CODM:** use a physical Android test device; emulator support is not guaranteed.

## 16. What to share with a teammate or ChatGPT

Share the public repository URL and this guide. Do **not** share:
- Authorization emails/letters or confidential case references.
- Passwords, one-time codes, recovery codes, tokens, cookies, or private keys.
- Raw HAR/PCAP captures, APKs, decompiled code, full device serials, account IDs, or personal data.
- `scope.json`, evidence folders, or private reports unless properly redacted and approved.

A teammate should clone the repository and follow this guide from section 1. They should create their own private scope file and use only their own authorized test setup.

## 17. Current project status

Passing automated tests and package builds show that the Python project installs and its tested code paths pass CI. They do not prove compatibility with every phone, Android build, emulator, or CODM release. No Activision server-side unlink API integration or unlink action is implemented in this version.


## Provider-aware unlink work orders

List the provider categories and their documented limitations:

`evo-unlink providers`

Generate a combined manual work order for the scoped test account:

`evo-unlink unlink-plan --scope scope.json --provider multiple --out evidence/unlink-work-order.json`

You can target one provider by replacing `multiple` with `activision`, `facebook`, `google`, `apple`, `game_center`, or `codm_game_link`.

Important distinctions:

- Activision Account Linking manages only the platform links actually exposed in that account page. Activision documents a 12-month interval for individual platform unlinking and may restrict requests for security reasons.
- Facebook and Google settings can revoke third-party app authorization. That does not, by itself, prove the CODM game-side identity association was removed.
- Sign in with Apple is separate from Apple Game Center. Stopping Sign in with Apple can sign the user out of the app.
- Game Center sign-out is an OS/account setting, not proof of a per-game CODM unlink.
- COD Mobile Help currently says an Activision account linked in-game cannot be unlinked through the documented flow. Stop before state changes for that relationship and use official support or a separately scoped test workflow. Do not assume every social provider follows the same rule.

The generated work order is deliberately manual-only. It does not automate sign-in, consume credentials or one-time codes, call private endpoints, or modify account links. It starts with `provider_action_executed=false` and `server_state=unknown`. Keep those values honest until separately supported evidence exists.


On Android, import and validate the same private test-only scope, then choose **Generate multi-provider unlink work order (manual only)**. The app exports the six-provider catalog and the same explicit non-execution / unknown-state guardrails. It does not perform the unlink.


## Preflight, capability checks, audit trail, and evidence receipts

First inspect the operations actually documented for each provider:

`evo-unlink capabilities --provider multiple`

Check whether the private test scope contains the required explicit approvals and rollback material:

`evo-unlink preflight --scope scope.json --provider multiple --out evidence/preflight.json`

The preflight intentionally remains blocked until the scope includes all of the following: a private authorization reference, `provider_unlink_test` in the activity allowlist, `change_authorized: true`, a written rollback plan, and references to pre-change baseline evidence. A passing preflight means only that these local scope gates are present; it does not grant provider authorization or enable automation.

Append a redacted local audit event:

`evo-unlink audit-event --case CASE-1 --provider google --event manual_observation --note "Reviewed provider settings; no game unlink confirmation."`

Verify the local hash chain:

`evo-unlink audit-verify evidence/audit.jsonl`

Create a receipt for a selected evidence file:

`evo-unlink evidence-receipt evidence/support-note.txt --case CASE-1 --provider activision --account-alias TEST-ALIAS --relationship platform_account_unlink --source-kind official_support`

Recheck it later:

`evo-unlink verify-receipt evidence/evidence-receipt.json --evidence-dir evidence`

A receipt confirms only that the file bytes still match the recorded SHA-256 and size. The audit chain detects accidental or unsophisticated edits but is not a digital signature or non-repudiation system. Neither feature authenticates the source or proves server-side unlinking.

The simulator is test-only and always returns `SIMULATED_ONLY`, `provider_action_executed=false`, and `server_state=unknown`. It cannot be used as a real provider action.
