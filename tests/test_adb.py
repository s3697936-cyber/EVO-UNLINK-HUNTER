import hashlib
import subprocess
from pathlib import Path

import pytest

from evo_unlink import adb


def test_rejects_invalid_package_name():
    with pytest.raises(ValueError, match="package_name"):
        adb.inventory_devices("../not-a-package")


def test_inventory_reports_connected_device_without_raw_serial(monkeypatch):
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        if command == ["/usr/bin/adb", "devices", "-l"]:
            return subprocess.CompletedProcess(
                command, 0,
                "List of devices attached\nSERIAL-SECRET device model:Pixel_8\n",
                "",
            )
        key = command[-1]
        values = {
            "ro.product.model": "Pixel 8",
            "ro.product.manufacturer": "Google",
            "ro.build.version.release": "16",
            "ro.build.version.sdk": "36",
        }
        return subprocess.CompletedProcess(command, 0, values.get(key, ""), "")

    monkeypatch.setattr(adb.shutil, "which", lambda _: "/usr/bin/adb")
    monkeypatch.setattr(adb.subprocess, "run", fake_run)

    result = adb.inventory_devices()

    device = result["devices"][0]
    assert device["device_alias"] == "ANDROID-01"
    assert device["device_type"] == "physical_or_remote"
    assert device["device_info"]["model"] == "Pixel 8"
    assert "SERIAL-SECRET" not in str(result)
    assert result["read_only"] is True
    assert len(calls) == 5


def test_inventory_adds_optional_package_version(monkeypatch):
    def fake_run(command, **kwargs):
        if command == ["/usr/bin/adb", "devices", "-l"]:
            return subprocess.CompletedProcess(
                command, 0, "List of devices attached\nSERIAL device\n", ""
            )
        if command[-3:-1] == ["pm", "path"]:
            return subprocess.CompletedProcess(
                command, 0, "package:/data/app/base.apk\n", ""
            )
        if "dumpsys" in command:
            return subprocess.CompletedProcess(
                command, 0, "versionCode=123 minSdk=28\nversionName=1.2.3\n", ""
            )
        return subprocess.CompletedProcess(command, 0, "value", "")

    monkeypatch.setattr(adb.shutil, "which", lambda _: "/usr/bin/adb")
    monkeypatch.setattr(adb.subprocess, "run", fake_run)

    result = adb.inventory_devices("com.example.test")
    package = result["devices"][0]["package"]
    assert package["installed"] is True
    assert package["version_name"] == "1.2.3"
    assert package["version_code"] == 123


def test_export_codm_global_copies_all_split_apks_and_hashes(tmp_path, monkeypatch):
    payloads = {
        "/data/app/pkg/base.apk": b"base-apk",
        "/data/app/pkg/split_config.arm64_v8a.apk": b"split-apk",
    }

    def fake_run(command, **kwargs):
        if command[-4:-1] == ["shell", "pm", "path"] and command[-1] == "com.activision.callofduty.shooter":
            return subprocess.CompletedProcess(
                command, 0,
                "package:/data/app/pkg/base.apk\n"
                "package:/data/app/pkg/split_config.arm64_v8a.apk\n",
                "",
            )
        if command[-3] == "pull":
            remote, local = command[-2], command[-1]
            Path(local).write_bytes(payloads[remote])
            return subprocess.CompletedProcess(command, 0, f"{remote}: 1 file pulled", "")
        raise AssertionError(command)

    monkeypatch.setattr(adb.shutil, "which", lambda _: "/usr/bin/adb")
    monkeypatch.setattr(adb.subprocess, "run", fake_run)
    output = tmp_path / "codm-global"

    manifest = adb.export_codm_global_apks("emulator-5554", output)

    assert len(manifest["files"]) == 2
    assert manifest["device_modified"] is False
    assert manifest["account_data_accessed"] is False
    assert manifest["files"][0]["sha256"] == hashlib.sha256(b"base-apk").hexdigest()
    assert (output / "base.apk").is_file()
    assert (output / "split_config.arm64_v8a.apk").is_file()


def test_export_refuses_other_packages_and_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(adb.shutil, "which", lambda _: "/usr/bin/adb")
    with pytest.raises(ValueError, match="restricted"):
        adb.export_codm_global_apks("serial", tmp_path / "new", "com.other.app")
    existing = tmp_path / "exists"
    existing.mkdir()
    with pytest.raises(ValueError, match="already exists"):
        adb.export_codm_global_apks("serial", existing)


def test_inventory_labels_emulator_targets(monkeypatch):
    def fake_run(command, **kwargs):
        if command == ["/usr/bin/adb", "devices", "-l"]:
            return subprocess.CompletedProcess(
                command, 0, "List of devices attached\nemulator-5554 device product:sdk_gphone64\n", ""
            )
        return subprocess.CompletedProcess(command, 0, "value", "")

    monkeypatch.setattr(adb.shutil, "which", lambda _: "/usr/bin/adb")
    monkeypatch.setattr(adb.subprocess, "run", fake_run)

    result = adb.inventory_devices()
    assert result["devices"][0]["device_type"] == "emulator"
