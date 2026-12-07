# CODM Global test plan

## Locked target profile

- Product: Call of Duty: Mobile
- Edition: Global
- Android package: `com.activision.callofduty.shooter`
- Environments: one physical Android test device and one Android Virtual Device (AVD)
- Account: tester-controlled authorized test account; use an alias only in records

## Test phases

### Phase 0 — Scope and workstation readiness

1. Copy `config/codm-global-test.example.json` to a private local `scope.json`.
2. Replace the authorization reference placeholder with a private case reference; do not commit confidential authorization details.
3. Confirm the authorization names the exact application, backend/API assets, account ownership requirement, testing window, and any rate or technique restrictions.
4. Run `evo-unlink validate-scope scope.json`.
5. Run `evo-unlink doctor --out evidence/doctor.json`.
6. Keep APKs, JADX output, observations, and reports out of Git.

### Phase 1 — Device discovery

Run `evo-unlink adb-devices --package com.activision.callofduty.shooter --out evidence/android-devices.json`.

Record both device types if connected. A physical device appears as a USB serial; an emulator usually appears as an emulator serial. Do not publish raw serials.

### Phase 2 — CODM Global APK acquisition

Install/update the official Global game on the test device using Google Play. Then copy all installed base/split APK files from exactly one selected device:

```bash
evo-unlink adb-export-codm-global --serial YOUR_ADB_SERIAL --out-dir analysis/codm-global-apks
```

The exporter is restricted to the Global package, refuses an existing output directory, copies APK files only, and writes SHA-256 hashes. It does not pull application databases, preferences, credentials, tokens, or session files. Repeat with a different output directory for the emulator only if CODM is installed there and runs normally.

### Phase 3 — Static review

Run APK inventory for each exported APK, then decompile the base APK with JADX. Preserve split APK hashes and exact game version. Analyze decoded manifest metadata and source inventory. Treat permissions/exported components as review leads, not findings by themselves.

### Phase 4 — Controlled runtime and protocol tests

Use the physical device as the primary runtime reference. Use the AVD as a secondary comparison only if CODM supports the environment.

1. Capture a baseline of each tester-owned account's linked providers and the visible in-app state.
2. Observe the normal linking/unlinking flow and record request/response metadata only where the authorization explicitly includes the relevant Activision-owned API assets.
3. Execute one bounded test case at a time from `docs/ADVANCED_TEST_MATRIX.md`: ownership enforcement, provider binding, state transitions, idempotency, stale-state handling, concurrency, replay resistance, cross-account isolation, session/context binding, origin protections, recovery consistency, error handling, rate controls, and auditability.
4. Use only tester-owned accounts or test accounts provisioned for the assessment. Keep request volume low and within written limits; do not run destructive load tests.
5. Do not collect or store passwords, access tokens, cookies, private keys, or other reusable secrets. Redact sensitive request and response fields before saving evidence.
6. Do not directly test third-party provider infrastructure (Google, Apple, Facebook, LINE, etc.) unless that provider's own assets are separately in scope.
7. Stop if a test affects another person's account, exposes unrelated data, causes unexpected lockout, or destabilizes a service.

### Phase 5 — Verification and reporting

- Record UI state separately from server state.
- Set server state to `unknown` unless independent server-side evidence is available.
- A logout, cleared cache, changed screen, or missing button is not proof of unlink.
- Prefer an authoritative server response, owner-provided audit record, or independent re-query tied to the tester-owned account.
- Hash evidence and generate an HTML/JSON report.
- Redact personal data and secrets before sharing any report.

## Physical Android setup

1. Install Android SDK Platform Tools on the host.
2. Enable Developer options and USB debugging on the test phone.
3. Connect by USB and approve the host fingerprint on the phone.
4. Run `adb devices -l` and select the exact device serial for APK export.

## Android Emulator setup

1. Install Android Studio and Android SDK Platform Tools.
2. Create an x86_64 AVD with Google APIs/Play Store where available.
3. Start the AVD and verify it appears in `adb devices -l`.
4. Install CODM Global only through Google Play if the Play Store image supports it.
5. Do not treat emulator-only behavior as proof of production-device behavior.

Android's Linux emulator acceleration depends on KVM and CPU virtualization support. If KVM is unavailable, prioritize the physical Android device rather than spending time on slow software emulation.

## Known limitations

- This project currently has no CODM server API integration and no unlink operation.
- Static analysis cannot prove how Activision's backend stores account relationships.
- Emulator compatibility and game availability are not guaranteed.
- A positive unlink conclusion requires independently verifiable server-side evidence within the approved test scope.
