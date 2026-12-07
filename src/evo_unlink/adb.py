"""Read-only ADB inventory and scoped APK export for Android devices/emulators."""
import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

_CODM_GLOBAL_PACKAGE = "com.activision.callofduty.shooter"
_PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+$")


def _run_adb(executable, serial, *arguments, timeout=8):
    return subprocess.run(
        [executable, "-s", serial, *arguments],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _property(executable, serial, key):
    result = _run_adb(executable, serial, "shell", "getprop", key)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"getprop {key} failed")
    return result.stdout.strip()


def _package_info(executable, serial, package_name):
    path_result = _run_adb(executable, serial, "shell", "pm", "path", package_name)
    installed = path_result.returncode == 0 and any(
        line.strip().startswith("package:") for line in path_result.stdout.splitlines()
    )
    if not installed:
        return {"package_name": package_name, "installed": False}

    details = _run_adb(executable, serial, "shell", "dumpsys", "package", package_name)
    version_name = None
    version_code = None
    if details.returncode == 0:
        for line in details.stdout.splitlines():
            line = line.strip()
            if version_name is None and line.startswith("versionName="):
                version_name = line.split("=", 1)[1].strip()
            if version_code is None and "versionCode=" in line:
                match = re.search(r"versionCode=(\d+)", line)
                if match:
                    version_code = int(match.group(1))
            if version_name is not None and version_code is not None:
                break
    return {
        "package_name": package_name,
        "installed": True,
        "version_name": version_name,
        "version_code": version_code,
    }


def inventory_devices(package_name=None):
    if package_name is not None and not _PACKAGE_RE.fullmatch(package_name):
        raise ValueError("package_name must be a valid Android package identifier.")
    executable = shutil.which("adb")
    if not executable:
        raise RuntimeError("adb not found. Install Android SDK Platform Tools.")
    result = subprocess.run(
        [executable, "devices", "-l"],
        capture_output=True,
        text=True,
        timeout=12,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"adb exited {result.returncode}")

    devices = []
    for line in result.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) < 2 or parts[1] not in {"device", "unauthorized", "offline"}:
            continue
        serial = parts[0]
        details = " ".join(parts[2:])
        record = {
            "device_alias": f"ANDROID-{len(devices) + 1:02d}",
            "device_type": "emulator" if serial.startswith("emulator-") else "physical_or_remote",
            "serial_sha256_prefix": hashlib.sha256(serial.encode("utf-8")).hexdigest()[:16],
            "state": parts[1],
            "details": details,
        }
        if parts[1] == "device":
            errors = []
            properties = {
                "model": "ro.product.model",
                "manufacturer": "ro.product.manufacturer",
                "android_release": "ro.build.version.release",
                "android_sdk": "ro.build.version.sdk",
            }
            record["device_info"] = {}
            for field, key in properties.items():
                try:
                    record["device_info"][field] = _property(executable, serial, key) or None
                except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                    errors.append(f"{field}: {exc}")
            if package_name:
                try:
                    record["package"] = _package_info(executable, serial, package_name)
                except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
                    errors.append(f"package: {exc}")
            if errors:
                record["metadata_errors"] = errors
        devices.append(record)

    return {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "device_count": len(devices),
        "devices": devices,
        "read_only": True,
        "note": "Raw device serials are not stored; package metadata is queried only when requested.",
    }


def export_codm_global_apks(serial, output_dir, package_name=_CODM_GLOBAL_PACKAGE):
    """Copy installed CODM Global APK splits from one explicitly selected device."""
    if not isinstance(serial, str) or not serial.strip():
        raise ValueError("An explicit ADB serial is required to select one device.")
    if package_name != _CODM_GLOBAL_PACKAGE:
        raise ValueError("APK export is restricted to the scoped CODM Global package.")
    target_dir = Path(output_dir)
    if target_dir.exists():
        raise ValueError("Output directory already exists; choose a new empty path.")
    executable = shutil.which("adb")
    if not executable:
        raise RuntimeError("adb not found. Install Android SDK Platform Tools.")

    paths_result = _run_adb(executable, serial, "shell", "pm", "path", package_name)
    if paths_result.returncode:
        raise RuntimeError(paths_result.stderr.strip() or "Unable to query installed package paths.")
    remote_paths = []
    for line in paths_result.stdout.splitlines():
        value = line.strip()
        if not value.startswith("package:"):
            continue
        remote = value[len("package:"):]
        name = Path(remote).name
        if not remote.startswith("/data/app/") or not name.endswith(".apk") or name in {"", ".", ".."}:
            raise RuntimeError("Device returned an unexpected APK path; export was refused.")
        remote_paths.append((remote, name))
    if not remote_paths:
        raise RuntimeError("CODM Global is not installed on the selected device.")

    target_dir.mkdir(parents=True, exist_ok=False)
    files = []
    try:
        for remote, name in remote_paths:
            target = target_dir / name
            if target.exists():
                raise RuntimeError("Duplicate APK split filename returned by device.")
            pulled = subprocess.run(
                [executable, "-s", serial, "pull", remote, str(target)],
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
            if pulled.returncode or not target.is_file() or target.stat().st_size == 0:
                raise RuntimeError(pulled.stderr.strip() or f"Failed to copy {name}.")
            digest = hashlib.sha256()
            with target.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            files.append({
                "file": name,
                "size_bytes": target.stat().st_size,
                "sha256": digest.hexdigest(),
            })
        manifest = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "package_name": package_name,
            "device_serial_sha256_prefix": hashlib.sha256(serial.encode("utf-8")).hexdigest()[:16],
            "files": files,
            "source": "installed package paths reported by Android Package Manager",
            "device_modified": False,
            "account_data_accessed": False,
        }
        (target_dir / "export-manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return manifest
    except Exception:
        shutil.rmtree(target_dir, ignore_errors=True)
        raise
