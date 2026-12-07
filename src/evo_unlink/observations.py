"""Append-only, alias-based observation log."""
import json
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_KINDS = {"ui_state", "app_behavior", "error", "server_evidence", "environment"}

def append_observation(path, case_id, kind, note, evidence=None):
    if kind not in ALLOWED_KINDS:
        raise ValueError(f"kind must be one of: {', '.join(sorted(ALLOWED_KINDS))}")
    if not case_id.strip() or not note.strip():
        raise ValueError("case_id and note are required.")
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id,
        "kind": kind,
        "note": note,
        "evidence": evidence or []
    }
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\\n")
    return record
