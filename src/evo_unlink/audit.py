"""Append-only local hash-chained audit records (integrity, not non-repudiation)."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64
EVENT_TYPES = {
    "preflight_completed",
    "operator_reviewed",
    "test_blocked",
    "provider_confirmation_recorded",
    "server_evidence_attached",
    "manual_observation",
}
_SENSITIVE_KEY = re.compile(r"(password|passcode|cookie|token|secret|authorization|email|player.?id|session)", re.I)
_SENSITIVE_VALUE = re.compile(r"(bearer\\s+|eyJ[a-zA-Z0-9_-]{10,}\\.|[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,})", re.I)


def _canonical(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reject_sensitive(value, path="record"):
    if isinstance(value, dict):
        for key, child in value.items():
            if _SENSITIVE_KEY.search(str(key)):
                raise ValueError(f"Sensitive field is not allowed in the audit log: {path}.{key}")
            _reject_sensitive(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_sensitive(child, f"{path}[{index}]")
    elif isinstance(value, str) and _SENSITIVE_VALUE.search(value):
        raise ValueError("Audit text appears to contain an email address or credential-like value.")


def _read_records(path):
    destination = Path(path)
    if not destination.exists():
        return []
    records = []
    for line_number, line in enumerate(destination.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid audit JSON on line {line_number}.") from exc
        if not isinstance(record, dict):
            raise ValueError(f"Audit line {line_number} must be an object.")
        records.append(record)
    return records


def verify_audit_log(path):
    records = _read_records(path)
    previous = GENESIS
    for index, record in enumerate(records, 1):
        supplied_hash = record.get("record_hash")
        body = {key: value for key, value in record.items() if key != "record_hash"}
        if record.get("sequence") != index or record.get("previous_hash") != previous:
            return {"valid": False, "records": len(records), "failed_sequence": index}
        expected = hashlib.sha256(_canonical(body)).hexdigest()
        if supplied_hash != expected:
            return {"valid": False, "records": len(records), "failed_sequence": index}
        previous = supplied_hash
    return {"valid": True, "records": len(records), "last_hash": previous}


def append_audit_event(path, case_id, provider, event_type, note, evidence_refs=None):
    if event_type not in EVENT_TYPES:
        raise ValueError(f"event_type must be one of: {', '.join(sorted(EVENT_TYPES))}")
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id is required.")
    if not isinstance(provider, str) or not provider.strip():
        raise ValueError("provider is required.")
    if not isinstance(note, str) or not note.strip() or len(note) > 500:
        raise ValueError("note must contain 1 to 500 characters.")
    record_body = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id.strip(),
        "provider": provider.strip(),
        "event_type": event_type,
        "note": note.strip(),
        "evidence_refs": evidence_refs or [],
        "state_change_performed_by_tool": False,
    }
    _reject_sensitive(record_body)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    current = verify_audit_log(destination)
    if not current["valid"]:
        raise ValueError(f"Audit log integrity check failed at sequence {current['failed_sequence']}.")
    record_body["sequence"] = current["records"] + 1
    record_body["previous_hash"] = current["last_hash"]
    record_body["record_hash"] = hashlib.sha256(_canonical(record_body)).hexdigest()
    with destination.open("a", encoding="utf-8", newline="\\n") as stream:
        stream.write(json.dumps(record_body, ensure_ascii=False, sort_keys=True) + "\\n")
    return record_body
