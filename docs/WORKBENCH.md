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

On some Linux distributions, Tkinter is packaged separately (for Debian/Kali/Ubuntu: `sudo apt install python3-tk`). Windows Python installers normally include it.

## Features

- Run local prerequisite diagnostics.
- Select and validate a private test-only scope JSON.
- List connected Android devices and CODM Global package metadata using read-only ADB queries.
- Generate a JSON checklist containing all 14 documented link-security test families.

The test-plan generator does not execute tests, send network traffic, log in, or change account state. Operators must perform any approved tests manually using the applicable authorized test environment and record evidence separately.

## Limitations

This is a desktop front-end, not a native Android application. Android devices are managed through Android Debug Bridge. A native Android companion would require a separate Android project and signing/build pipeline.
