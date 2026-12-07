import zipfile

import pytest

from evo_unlink.jadx import decompile_apk


def make_apk(path):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("classes.dex", b"dex")


def test_rejects_existing_output_before_tool_lookup(tmp_path):
    apk = tmp_path / "test.apk"
    make_apk(apk)
    output = tmp_path / "out"
    output.mkdir()
    with pytest.raises(ValueError, match="already exists"):
        decompile_apk(apk, output)


def test_rejects_invalid_timeout(tmp_path):
    apk = tmp_path / "test.apk"
    make_apk(apk)
    with pytest.raises(ValueError, match="timeout"):
        decompile_apk(apk, tmp_path / "out", timeout=0)


def test_rejects_invalid_apk(tmp_path):
    apk = tmp_path / "bad.apk"
    apk.write_text("nope", encoding="utf-8")
    with pytest.raises(ValueError, match="valid ZIP/APK"):
        decompile_apk(apk, tmp_path / "out")
