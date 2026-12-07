"""Local environment diagnostics; probes tool versions without touching devices."""
import platform
import shutil
import subprocess
import sys


def _probe_tool(name, arguments):
    executable = shutil.which(name)
    if not executable:
        return {"available": False, "version": None, "error": "not found on PATH"}
    try:
        result = subprocess.run(
            [executable, *arguments],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": True, "version": None, "error": str(exc)}
    output = (result.stdout or result.stderr).strip()
    version = " | ".join(output.splitlines()[:2])[:240] or None
    return {
        "available": True,
        "version": version,
        "exit_code": result.returncode,
        "error": None if result.returncode == 0 else "version command returned a non-zero exit code",
    }


def collect_diagnostics():
    """Describe local prerequisites without enumerating or modifying Android devices."""
    return {
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "tools": {
            "adb": _probe_tool("adb", ["version"]),
            "jadx": _probe_tool("jadx", ["--version"]),
        },
        "scope": "Local prerequisite check only; no device connection or app inspection is performed.",
    }
