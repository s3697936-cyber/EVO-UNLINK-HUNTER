"""Generate safe, provider-aware manual unlink work orders.

No network calls, browser automation, credential handling, or account mutation
are performed by this module.
"""
from datetime import datetime, timezone

from .provider_catalog import resolve_providers

SCHEMA_VERSION = 1

def build_unlink_plan(scope, provider_id):
    if not isinstance(scope, dict):
        raise ValueError("A validated scope object is required.")
    if scope.get("test_only") is not True or scope.get("environment") != "test":
        raise ValueError("Unlink work orders require a validated test-only scope.")
    case_id = scope.get("case_id")
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("Scope case_id is required.")
    assets = scope.get("assets")
    if not isinstance(assets, list) or not assets or any(
        not isinstance(asset, dict)
        or not isinstance(asset.get("identifier"), str)
        or not asset["identifier"].strip()
        for asset in assets
    ):
        raise ValueError("A validated scope must contain at least one identified asset.")
    allowed = scope.get("allowed_activities")
    if not isinstance(allowed, list) or not all(isinstance(item, str) for item in allowed):
        raise ValueError("Scope allowed_activities must be a list of strings.")
    accounts = scope.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        raise ValueError("At least one scoped test account is required.")
    aliases = []
    for account in accounts:
        if (
            not isinstance(account, dict)
            or account.get("owner_confirmed") is not True
            or not isinstance(account.get("alias"), str)
            or not account["alias"].strip()
        ):
            raise ValueError("Every account must be owner-confirmed and represented by a non-empty alias.")
        aliases.append(account["alias"].strip())
    if len(set(aliases)) != len(aliases):
        raise ValueError("Scoped account aliases must be unique.")

    providers = resolve_providers(provider_id)
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id.strip(),
        "environment": "test",
        "account_aliases": aliases,
        "requested_provider_selection": provider_id,
        "execution_mode": "manual_operator_handoff_only",
        "provider_work_orders": providers,
        "global_guardrails": [
            "No provider action is executed by this work order.",
            "Use only the scoped test accounts and the provider's own official controls.",
            "Never enter passwords, one-time codes, cookies, access tokens, refresh tokens, or session data into EVØ UNLINK HUNTER.",
            "Do not automate login, bypass verification, replay requests, or call undocumented/private endpoints.",
            "Provider permission revocation is not automatically equivalent to removing the game-side account association.",
            "Do not mark an unlink successful based only on logout, cache clearing, UI disappearance, or a client-side message.",
            "If the provider does not expose a documented action for this relationship, record blocked and contact official support.",
            "Record unknown when independent server-side confirmation is unavailable.",
        ],
        "status": "planned",
        "provider_action_executed": False,
        "server_state": "unknown",
        "independently_verified": False,
    }
