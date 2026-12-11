"""Strict validation for a test-only assessment scope."""
import json
from pathlib import Path


class ScopeError(ValueError):
    """Raised when an assessment scope is incomplete or unsafe."""


def load_scope(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ScopeError(f"Cannot read valid scope JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ScopeError("Scope root must be a JSON object.")
    if data.get("test_only") is not True or data.get("environment") != "test":
        raise ScopeError("Refusing to proceed: test_only=true and environment=test are required.")
    if not isinstance(data.get("case_id"), str) or not data["case_id"].strip():
        raise ScopeError("case_id must be a non-empty string.")

    assets = data.get("assets")
    if not isinstance(assets, list) or not assets:
        raise ScopeError("At least one explicitly scoped asset is required.")
    if any(
        not isinstance(asset, dict)
        or not isinstance(asset.get("identifier"), str)
        or not asset["identifier"].strip()
        for asset in assets
    ):
        raise ScopeError("Every scoped asset must be an object with a non-empty identifier.")

    accounts = data.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        raise ScopeError("At least one test-account alias is required.")
    if any(
        not isinstance(account, dict)
        or account.get("owner_confirmed") is not True
        or not isinstance(account.get("alias"), str)
        or not account["alias"].strip()
        for account in accounts
    ):
        raise ScopeError(
            "Every test account must have a non-empty alias and owner_confirmed=true."
        )
    aliases = [account["alias"].strip() for account in accounts]
    if len(set(aliases)) != len(aliases):
        raise ScopeError("Test-account aliases must be unique after trimming whitespace.")

    activities = data.get("allowed_activities")
    if not isinstance(activities, list) or not all(
        isinstance(activity, str) for activity in activities
    ):
        raise ScopeError("allowed_activities must be a list of strings.")
    if not set(activities).intersection({
        "static_apk_analysis",
        "read_only_device_inventory",
        "read_only_apk_export",
        "manual_ui_observation",
        "evidence_integrity",
    }):
        raise ScopeError("No recognized safe activity is enabled.")
    return data
