import subprocess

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
