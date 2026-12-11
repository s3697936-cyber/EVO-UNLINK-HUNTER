# Desktop Assessment Workbench

The optional desktop interface uses Python's standard-library Tkinter module; it adds no third-party runtime dependency.

## Launch

After installing the package in a Python 3.11+ virtual environment:

```bash
evo-unlink gui
```

Or:

```bash
python -m evo_unlink.cli gui
```

On some Linux distributions, Tkinter is packaged separately (for Debian/Kali/Ubuntu: `sudo apt install python3-tk`). Windows Python installers normally include it. A graphical desktop session is required; headless servers should use the CLI.

## Features

- Run local prerequisite diagnostics.
- Select and validate a private test-only scope JSON.
- List connected Android devices and CODM Global package metadata using read-only ADB queries.
- Generate a JSON checklist containing all 14 documented link-security test families. The selected scope is validated with the same strict validator used by the CLI before generation.
- Prevent overlapping background CLI jobs; command output is returned to the interface without blocking the window.

## Test-plan workflow

1. Select the private `scope.json` file.
2. Choose **Validate scope** and confirm that validation succeeds.
3. Choose **Generate 14-case test plan** and select a local output path.
4. Record outcomes and evidence references only after an approved manual test. Use `not_run`, `pass`, `fail`, `blocked`, or `inconclusive` as the case status.
5. Keep server-side confirmation as `unknown` unless supported by independent, authorized server-side evidence.

The generator does not execute tests, send network traffic, log in, or change account state. It creates a checklist for human execution and evidence recording.

## Limitations

This is the desktop front-end; it is not itself a native Android app. Android devices are managed through Android Debug Bridge. A separate offline native Android companion now exists for scope validation, checklist export, file hashing, and local observations; it does not run ADB or interact with CODM. Neither interface automates Activision or identity-provider operations.
