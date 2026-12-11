"""Create and check evidence-file receipts without claiming source authenticity."""
import hashlib
from datetime import datetime, timezone
from pathlib import Path


def create_receipt(file_path, case_id, provider, account_alias, relationship, source_kind):
    path = Path(file_path)
    if not path.is_file() or path.is_symlink():
        raise ValueError("Evidence must be a regular, non-symlink file.")
    required = {
        "case_id": case_id,
        "provider": provider,
        "account_alias": account_alias,
        "relationship": relationship,
        "source_kind": source_kind,
    }
    for key, value in required.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} is required.")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        **{key: value.strip() for key, value in required.items()},
        "file_name": path.name,
        "file_size": path.stat().st_size,
        "sha256": digest.hexdigest(),
        "integrity_check": "sha256_computed",
        "source_authenticity_verified": False,
        "server_state_verified": False,
        "interpretation": "File integrity can be checked later; this receipt does not prove who created the file or whether the provider's server state changed.",
    }


def verify_receipt(receipt, evidence_directory):
    if not isinstance(receipt, dict):
        raise ValueError("Receipt must be a JSON object.")
    name = receipt.get("file_name")
    if not isinstance(name, str) or not name or Path(name).name != name:
        raise ValueError("Receipt file_name must be a plain file name.")
    path = Path(evidence_directory) / name
    if not path.is_file() or path.is_symlink():
        return {"valid": False, "reason": "evidence_file_missing_or_not_regular"}
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    valid = actual == receipt.get("sha256") and path.stat().st_size == receipt.get("file_size")
    return {
        "valid": valid,
        "sha256_matches": actual == receipt.get("sha256"),
        "size_matches": path.stat().st_size == receipt.get("file_size"),
        "source_authenticity_verified": False,
        "server_state_verified": False,
    }
