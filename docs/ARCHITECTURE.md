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
Linux/Kali and Windows use the same Python CLI. Physical Android devices and emulators connect through host ADB; no agent is installed on Android. A future GUI can wrap the CLI without moving secrets or captures to a cloud service.

## Verification model
UI state and server state are independent. Never infer a server-side unlink from logout, cache clearing, a missing provider button, or a local screen change. Without a trusted authorized server-side source, the result is unknown.

## External tools
ADB documentation: https://developer.android.com/tools/adb
JADX documentation: https://github.com/skylot/jadx
