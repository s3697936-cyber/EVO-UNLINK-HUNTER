"""Safe wrapper for local, read-only JADX decompilation of a test APK."""
import shutil
import subprocess
import zipfile
from pathlib import Path


def decompile_apk(apk_path, output_dir, timeout=180):
    """Decompile APK to a new local directory; never executes or modifies the APK."""
    apk = Path(apk_path).expanduser().resolve()
    output = Path(output_dir).expanduser().resolve()
    if not isinstance(timeout, int) or isinstance(timeout, bool) or not 1 <= timeout <= 1800:
        raise ValueError("timeout must be an integer between 1 and 1800 seconds.")
    if not apk.is_file():
        raise FileNotFoundError(apk)
    if not zipfile.is_zipfile(apk):
        raise ValueError("Input is not a valid ZIP/APK archive.")
    if output.exists():
        raise ValueError(f"Output path already exists; refusing to overwrite: {output}")
    if output == apk or apk in output.parents:
        raise ValueError("Output directory must not be the APK or inside the APK path.")
    executable = shutil.which("jadx")
    if not executable:
        raise RuntimeError("jadx not found. Install JADX and ensure it is on PATH.")
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(
            [executable, "-d", str(output), str(apk)],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"JADX exceeded the {timeout}-second timeout.") from exc
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(message or f"JADX exited with status {result.returncode}.")
    return {
        "apk": apk.name,
        "output_dir": str(output),
        "tool": "jadx",
        "returncode": result.returncode,
        "read_only_input": True,
        "note": "Static decompilation output only; no APK code was executed.",
    }
