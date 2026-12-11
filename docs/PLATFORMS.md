# Platform setup

## Kali Linux

Install Python, ADB Platform Tools, and JADX using the distribution packages:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip adb jadx
```

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
evo-unlink --version
pytest
```

If the Kali package repository does not provide JADX, install JADX from its official release instructions and ensure the `jadx` executable is on `PATH`.

## Windows 10/11

Install Python 3.11 or newer and Git. Install Android SDK Platform Tools if you need a physical device or emulator. Install JADX separately only if static decompilation is required.

In PowerShell, from the repository root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\evo-unlink.exe --version
.\.venv\Scripts\python.exe -m pytest
```

## Physical Android device

1. Enable Developer options and USB debugging on the test device.
2. Connect it to the analysis computer and approve the debugging authorization prompt on the device.
3. Confirm ADB can see it: `adb devices -l`.
4. Run read-only inventory: `evo-unlink adb-devices --out evidence/adb-devices.json`.
5. If needed, query only the CODM package installation/version metadata: `evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/codm-package.json`.

The tool records a generated device alias and a truncated hash of the serial, not the raw serial. It does not read account credentials, app databases, tokens, or session material.

## Android Emulator

1. Install Android Studio and the Android SDK Platform Tools.
2. Create and start an Android Virtual Device (AVD) using a test image.
3. Confirm the emulator appears in `adb devices -l`.
4. Use the same `adb-devices` command as for a physical device.

The CODM analysis runs on the host computer and uses ADB read-only queries; no CODM agent or instrumentation is installed. A separate optional offline companion app can be installed on Android for scope validation, file hashing, and manual evidence notes only.

## Static APK review

Use a legally obtained test APK and keep it local:

```bash
evo-unlink apk-inventory /path/to/test.apk --out evidence/apk-inventory.json
evo-unlink jadx-decompile /path/to/test.apk --out-dir analysis/jadx
```

The APK is not executed, patched, or repackaged. JADX output may contain proprietary application code; do not upload it to a public repository or share it outside the approved assessment scope.


## Native Android companion

The offline Android app is maintained separately in android-companion/. Build it with Android Studio, Android SDK Platform 35, JDK 17, and Gradle 8.9. It supports strict scope import/validation, manual test-plan export, SHA-256 hashing of explicitly selected files, and local observation notes. It has no Internet permission and does not access CODM private app data or perform unlink operations.

See android-companion/README.md for the companion-specific details.
