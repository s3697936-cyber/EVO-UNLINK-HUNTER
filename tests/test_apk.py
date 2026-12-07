import zipfile

import pytest

from evo_unlink.apk import inventory_apk


def test_inventory_hashes_entries_without_modifying_apk(tmp_path):
    apk = tmp_path / "sample.apk"
    with zipfile.ZipFile(apk, "w") as archive:
        archive.writestr("AndroidManifest.xml", b"manifest")
        archive.writestr("classes.dex", b"dex-data")
    before = apk.read_bytes()

    result = inventory_apk(apk)

    assert result["entry_count"] == 2
    assert result["sha256"]
    assert apk.read_bytes() == before


def test_rejects_non_zip_apk(tmp_path):
    apk = tmp_path / "bad.apk"
    apk.write_text("not an apk", encoding="utf-8")
    with pytest.raises(ValueError, match="valid ZIP/APK"):
        inventory_apk(apk)
