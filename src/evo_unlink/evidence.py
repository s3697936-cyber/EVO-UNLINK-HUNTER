"""SHA-256 evidence manifest utilities."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def sha256_file(path, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()

def build_manifest(root, output=None):
    base = Path(root).resolve()
    if not base.is_dir():
        raise ValueError(f"Evidence directory does not exist: {base}")
    output_path = Path(output).resolve() if output else None
    entries = []
    for item in sorted(p for p in base.rglob("*") if p.is_file()):
        if output_path and item.resolve() == output_path:
            continue
        entries.append({
            "path": item.relative_to(base).as_posix(),
            "size_bytes": item.stat().st_size,
            "sha256": sha256_file(item)
        })
    manifest = {
        "algorithm": "SHA-256",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root": base.name,
        "files": entries
    }
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
