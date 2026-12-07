"""Read-only ADB inventory using fixed commands only."""
import shutil
import subprocess
from datetime import datetime, timezone

def inventory_devices():
    executable = shutil.which("adb")
    if not executable:
        raise RuntimeError("adb not found. Install Android SDK Platform Tools.")
    result = subprocess.run(
        [executable, "devices", "-l"], capture_output=True, text=True,
        timeout=12, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"adb exited {result.returncode}")
    devices = []
    for line in result.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] in {"device", "unauthorized", "offline"}:
            devices.append({
                "serial_alias": parts[0],
                "state": parts[1],
                "details": " ".join(parts[2:])
            })
    return {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "device_count": len(devices),
        "devices": devices,
        "read_only": True
    }
