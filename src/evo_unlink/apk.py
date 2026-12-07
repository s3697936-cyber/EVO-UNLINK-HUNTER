"""Read-only APK/ZIP inventory with bounded-memory SHA-256 hashing."""
import hashlib
import zipfile
from pathlib import Path


def _hash_stream(stream, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(chunk_size), b""):
        digest.update(chunk)
    return digest.hexdigest()


def inventory_apk(path):
    apk = Path(path).expanduser()
    if not apk.is_file():
        raise FileNotFoundError(apk)
    if not zipfile.is_zipfile(apk):
        raise ValueError("Input is not a valid ZIP/APK archive.")
    with apk.open("rb") as stream:
        overall = _hash_stream(stream)
    with zipfile.ZipFile(apk) as archive:
        entries = []
        for info in sorted(archive.infolist(), key=lambda item: item.filename):
            if info.is_dir():
                continue
            with archive.open(info, "r") as entry:
                digest = _hash_stream(entry)
            entries.append({
                "name": info.filename,
                "size_bytes": info.file_size,
                "compressed_bytes": info.compress_size,
                "sha256": digest,
            })
    return {
        "file": apk.name,
        "size_bytes": apk.stat().st_size,
        "sha256": overall,
        "entry_count": len(entries),
        "entries": entries,
        "note": "Read-only archive inventory; binary Android XML is not decoded here.",
    }
