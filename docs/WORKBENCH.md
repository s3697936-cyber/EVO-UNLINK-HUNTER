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

This is a desktop front-end, not a native Android application. Android devices are managed through Android Debug Bridge. A native Android companion would require a separate Android project and signing/build pipeline. The GUI does not automate Activision or identity-provider operations.


## Provider-aware work orders

Select a provider from the dropdown (or leave `multiple`) and choose **Generate work order**. The saved JSON contains the provider-specific management steps, relationship semantics, restrictions, and guardrails. This workflow is manual-only; it never signs in, submits an unlink request, or changes account state.
