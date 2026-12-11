"""SHA-256 evidence manifest utilities that do not follow symlinks outside the vault."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path, chunk_size=1024 * 1024):
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size < 1:
        raise ValueError("chunk_size must be a positive integer.")
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(root, output=None):
    base = Path(root).expanduser().resolve()
    if not base.is_dir():
        raise ValueError(f"Evidence directory does not exist: {base}")
    output_path = None
    if output:
        output_candidate = Path(output).expanduser()
        if any(part.is_symlink() for part in (output_candidate, *output_candidate.parents)):
            raise ValueError("Evidence manifest output path must not traverse a symbolic link.")
        if output_candidate.exists() and not output_candidate.is_file():
            raise ValueError("Evidence manifest output path must be a regular file.")
        output_path = output_candidate.resolve()
    entries = []
    for item in sorted(base.rglob("*")):
        # A symlink may point outside the evidence directory; never follow it.
        if item.is_symlink() or not item.is_file():
            continue
        resolved = item.resolve()
        try:
            resolved.relative_to(base)
        except ValueError:
            continue
        if output_path and resolved == output_path:
            continue
        entries.append({
            "path": item.relative_to(base).as_posix(),
            "size_bytes": item.stat().st_size,
            "sha256": sha256_file(item),
        })
    manifest = {
        "algorithm": "SHA-256",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root": base.name,
        "files": entries,
        "symlinks_followed": False,
    }
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
