"""Read-only APK/ZIP inventory; no code execution or modification."""
import hashlib
import zipfile
from pathlib import Path

def inventory_apk(path):
    apk = Path(path)
    if not apk.is_file():
        raise FileNotFoundError(apk)
    overall = hashlib.sha256(apk.read_bytes()).hexdigest()
    if not zipfile.is_zipfile(apk):
        raise ValueError("Input is not a valid ZIP/APK archive.")
    with zipfile.ZipFile(apk) as archive:
        entries = []
        for info in sorted(archive.infolist(), key=lambda item: item.filename):
            if info.is_dir():
                continue
            raw = archive.read(info.filename)
            entries.append({
                "name": info.filename,
                "size_bytes": info.file_size,
                "compressed_bytes": info.compress_size,
                "sha256": hashlib.sha256(raw).hexdigest()
            })
    return {
        "file": apk.name,
        "size_bytes": apk.stat().st_size,
        "sha256": overall,
        "entry_count": len(entries),
        "entries": entries,
        "note": "Read-only archive inventory; binary Android XML is not decoded here."
    }
