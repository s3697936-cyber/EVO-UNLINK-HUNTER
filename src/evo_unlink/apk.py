"""Read-only APK/ZIP inventory with bounded-memory hashing and archive safety limits."""
import hashlib
import zipfile
from pathlib import Path

MAX_ARCHIVE_ENTRIES = 100_000
MAX_ENTRY_UNCOMPRESSED_BYTES = 2 * 1024 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 8 * 1024 * 1024 * 1024
MAX_COMPRESSION_RATIO = 5_000


def _hash_stream(stream, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(chunk_size), b""):
        digest.update(chunk)
    return digest.hexdigest()


def _validate_archive(infos):
    if len(infos) > MAX_ARCHIVE_ENTRIES:
        raise ValueError(f"Archive contains more than {MAX_ARCHIVE_ENTRIES} entries.")
    total_uncompressed = 0
    for info in infos:
        if info.is_dir():
            continue
        if info.flag_bits & 0x1:
            raise ValueError(f"Encrypted archive entry is not supported: {info.filename}")
        if info.file_size > MAX_ENTRY_UNCOMPRESSED_BYTES:
            raise ValueError(f"Archive entry exceeds the uncompressed size limit: {info.filename}")
        total_uncompressed += info.file_size
        if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
            raise ValueError("Archive exceeds the total uncompressed size limit.")
        if info.file_size and not info.compress_size:
            raise ValueError(f"Archive entry has an invalid compressed size: {info.filename}")
        if info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
            raise ValueError(f"Archive entry exceeds the compression ratio limit: {info.filename}")
    return total_uncompressed


def inventory_apk(path):
    apk = Path(path).expanduser()
    if not apk.is_file():
        raise FileNotFoundError(apk)
    if not zipfile.is_zipfile(apk):
        raise ValueError("Input is not a valid ZIP/APK archive.")
    with apk.open("rb") as stream:
        overall = _hash_stream(stream)
    with zipfile.ZipFile(apk) as archive:
        infos = archive.infolist()
        total_uncompressed = _validate_archive(infos)
        entries = []
        for info in sorted(infos, key=lambda item: item.filename):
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
        "total_uncompressed_bytes": total_uncompressed,
        "entries": entries,
        "safety_limits": {
            "max_archive_entries": MAX_ARCHIVE_ENTRIES,
            "max_entry_uncompressed_bytes": MAX_ENTRY_UNCOMPRESSED_BYTES,
            "max_total_uncompressed_bytes": MAX_TOTAL_UNCOMPRESSED_BYTES,
            "max_compression_ratio": MAX_COMPRESSION_RATIO,
        },
        "note": "Read-only archive inventory; archive size and compression limits are enforced.",
    }
