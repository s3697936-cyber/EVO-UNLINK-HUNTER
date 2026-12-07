import zipfile

import pytest

from evo_unlink import apk


def _archive(path, files):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)


def test_inventory_apk_hashes_entries(tmp_path):
    path = tmp_path / "sample.apk"
    _archive(path, {"AndroidManifest.xml": b"manifest", "classes.dex": b"dex"})
    result = apk.inventory_apk(path)
    assert result["entry_count"] == 2
    assert result["total_uncompressed_bytes"] == 12
    assert len(result["sha256"]) == 64
    assert result["safety_limits"]["max_archive_entries"] > 0


def test_rejects_excessive_entry_count(tmp_path, monkeypatch):
    path = tmp_path / "many.apk"
    _archive(path, {"a": b"1", "b": b"2"})
    monkeypatch.setattr(apk, "MAX_ARCHIVE_ENTRIES", 1)
    with pytest.raises(ValueError, match="entries"):
        apk.inventory_apk(path)


def test_rejects_excessive_compression_ratio(tmp_path, monkeypatch):
    path = tmp_path / "compressed.apk"
    _archive(path, {"payload": b"A" * 10000})
    monkeypatch.setattr(apk, "MAX_COMPRESSION_RATIO", 1)
    with pytest.raises(ValueError, match="compression ratio"):
        apk.inventory_apk(path)


def test_rejects_non_zip_input(tmp_path):
    path = tmp_path / "not.apk"
    path.write_bytes(b"not a zip")
    with pytest.raises(ValueError, match="valid ZIP"):
        apk.inventory_apk(path)


def test_missing_apk_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        apk.inventory_apk(tmp_path / "missing.apk")
