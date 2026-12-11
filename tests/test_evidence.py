import hashlib

import pytest

from evo_unlink.evidence import build_manifest, sha256_file


def test_hash_and_manifest(tmp_path):
    item = tmp_path / "sample.txt"
    item.write_text("evidence", encoding="utf-8")
    digest = sha256_file(item)
    manifest = build_manifest(tmp_path)
    assert len(digest) == 64
    assert manifest["files"][0]["sha256"] == digest
    assert manifest["files"][0]["sha256"] == hashlib.sha256(b"evidence").hexdigest()
    assert manifest["symlinks_followed"] is False


def test_manifest_excludes_its_own_output(tmp_path):
    item = tmp_path / "sample.txt"
    item.write_text("evidence", encoding="utf-8")
    output = tmp_path / "manifest.json"
    manifest = build_manifest(tmp_path, output)
    assert [entry["path"] for entry in manifest["files"]] == ["sample.txt"]
    assert output.is_file()


def test_manifest_does_not_follow_symlinks_outside_vault(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    outside = tmp_path / "private-outside.txt"
    outside.write_text("must not be hashed", encoding="utf-8")
    link = vault / "external-link.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available on this runner.")
    manifest = build_manifest(vault)
    assert manifest["files"] == []


def test_hash_rejects_invalid_chunk_size(tmp_path):
    item = tmp_path / "sample.txt"
    item.write_text("evidence", encoding="utf-8")
    with pytest.raises(ValueError):
        sha256_file(item, 0)


def test_manifest_refuses_symlink_output_target(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    outside = tmp_path / "outside.json"
    outside.write_text("preserve me", encoding="utf-8")
    link = vault / "manifest.json"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available on this runner.")
    with pytest.raises(ValueError, match="must not traverse a symbolic link"):
        build_manifest(vault, link)
    assert outside.read_text(encoding="utf-8") == "preserve me"


def test_manifest_refuses_symlink_parent_directory(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    outside_dir = tmp_path / "outside"
    outside_dir.mkdir()
    link_dir = vault / "export"
    try:
        link_dir.symlink_to(outside_dir, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available on this runner.")
    with pytest.raises(ValueError, match="must not traverse a symbolic link"):
        build_manifest(vault, link_dir / "manifest.json")
    assert list(outside_dir.iterdir()) == []
