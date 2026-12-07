from evo_unlink.evidence import build_manifest, sha256_file

def test_hash_and_manifest(tmp_path):
    item = tmp_path / "sample.txt"
    item.write_text("evidence", encoding="utf-8")
    digest = sha256_file(item)
    manifest = build_manifest(tmp_path)
    assert len(digest) == 64
    assert manifest["files"][0]["sha256"] == digest
