# EVØ Assessment Companion for Android

This is an offline Android companion for the desktop EVØ UNLINK HUNTER toolkit.

## Features

- Import a private scope JSON through Android's Storage Access Framework and validate the test-only flag, environment, scoped assets, owned account aliases, and safe activity allowlist.
- Generate the same 14-case manual assessment checklist used by the Python workbench.
- Export a combined multi-provider unlink work order for Activision, Facebook, Google, Apple Sign in with Apple, Apple Game Center, and CODM in-game link settings. The work order is manual-only and starts with provider_action_executed=false and server_state=unknown.
- Calculate SHA-256 for a user-selected file using a streaming reader (up to 4 GiB) and export a hash record.
- Save manual observations in app-private storage and export them through the Android document picker.

## Build

Requirements: Android Studio, Android SDK Platform 35, JDK 17, and Gradle 8.9. Open this directory as a Gradle project, configure Gradle 8.9 if prompted, and build the debug APK. From a terminal with Gradle 8.9 on PATH, run: `gradle -p android-companion :app:assembleDebug`.

The GitHub Actions workflow also builds the debug APK and publishes it as a workflow artifact.

## Privacy and limits

- The manifest intentionally declares no Internet permission.
- No account login, Activision API calls, unlink operation, token/cookie/password collection, or app-private CODM data access is implemented.
- The app reads only files the operator explicitly selects through the system document picker. The provider catalog is bundled read-only and the exported work order performs no network or account action.
- Observation records stay in the app's private storage until the operator explicitly exports them.
- The test plan is manual. A generated plan, UI observation, or local hash does not prove server-side unlink state.

This companion is not a substitute for the host CLI: it does not run ADB, JADX, APK split export, or host-side static analysis.
