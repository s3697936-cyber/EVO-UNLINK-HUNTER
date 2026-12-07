"""Strict validation for a test-only assessment scope."""
import json
from pathlib import Path

class ScopeError(ValueError):
    pass

def load_scope(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ScopeError(f"Cannot read valid scope JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ScopeError("Scope root must be a JSON object.")
    if data.get("test_only") is not True or data.get("environment") != "test":
        raise ScopeError("Refusing to proceed: test_only=true and environment=test are required.")
    if not str(data.get("case_id", "")).strip():
        raise ScopeError("case_id is required.")
    if not isinstance(data.get("assets"), list) or not data["assets"]:
        raise ScopeError("At least one explicitly scoped asset is required.")
    accounts = data.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        raise ScopeError("At least one test-account alias is required.")
    if any(a.get("owner_confirmed") is not True for a in accounts):
        raise ScopeError("Every test account must have owner_confirmed=true.")
    if not set(data.get("allowed_activities", [])).intersection({
        "static_apk_analysis", "read_only_device_inventory",
        "manual_ui_observation", "evidence_integrity"
    }):
        raise ScopeError("No recognized safe activity is enabled.")
    return data
