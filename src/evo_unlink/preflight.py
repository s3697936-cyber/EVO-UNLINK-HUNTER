"""Readiness gates for provider unlink tests; no provider action is performed."""
from .provider_runtime import capability_matrix

STATE_CHANGE_ACTIVITY = "provider_unlink_test"


def evaluate_preflight(scope, provider_id="multiple"):
    if not isinstance(scope, dict):
        raise ValueError("A validated test scope object is required.")
    if scope.get("test_only") is not True or scope.get("environment") != "test":
        raise ValueError("Preflight refuses non-test scopes.")
    accounts = scope.get("accounts")
    if not isinstance(accounts, list) or not accounts:
        raise ValueError("At least one test account is required.")
    if any(
        not isinstance(item, dict)
        or item.get("owner_confirmed") is not True
        or not isinstance(item.get("alias"), str)
        or not item["alias"].strip()
        for item in accounts
    ):
        raise ValueError("Every test account must be owner-confirmed and have a non-empty alias.")
    aliases = [item["alias"].strip() for item in accounts]
    if len(set(aliases)) != len(aliases):
        raise ValueError("Test-account aliases must be unique.")

    missing = []
    auth_ref = scope.get("authorization_reference")
    if not isinstance(auth_ref, str) or not auth_ref.strip() or "REPLACE_WITH" in auth_ref:
        missing.append("authorization_reference must point to the private authorization record")
    activities = scope.get("allowed_activities")
    if not isinstance(activities, list) or STATE_CHANGE_ACTIVITY not in activities:
        missing.append(f"allowed_activities must explicitly include {STATE_CHANGE_ACTIVITY}")
    authorization_scope = scope.get("authorization_scope")
    authorized_providers = (
        authorization_scope.get("providers", [])
        if isinstance(authorization_scope, dict) else []
    )
    authorized_actions = (
        authorization_scope.get("actions", [])
        if isinstance(authorization_scope, dict) else []
    )
    required_providers = [item["provider"] for item in capability_matrix(provider_id)]
    if (
        not isinstance(authorized_providers, list)
        or not all(isinstance(item, str) for item in authorized_providers)
        or not set(required_providers).issubset(set(authorized_providers))
    ):
        missing.append("authorization_scope.providers must explicitly cover every selected provider")
    if (
        not isinstance(authorized_actions, list)
        or not all(isinstance(item, str) for item in authorized_actions)
        or "unlink_test" not in authorized_actions
    ):
        missing.append("authorization_scope.actions must explicitly include unlink_test")
    if scope.get("change_authorized") is not True:
        missing.append("change_authorized must be true for this exact test scope")
    rollback = scope.get("rollback_plan")
    if not isinstance(rollback, str) or len(rollback.strip()) < 20:
        missing.append("rollback_plan must describe how to restore the pre-test state")
    prior = scope.get("pre_change_state_evidence")
    if not isinstance(prior, list) or not prior or not all(
        isinstance(value, str) and value.strip() for value in prior
    ):
        missing.append("pre_change_state_evidence must contain references to saved baseline evidence")

    capabilities = capability_matrix(provider_id)
    unsupported = [
        item["provider"] for item in capabilities
        if item["execution"] == "official_support_only"
    ]
    return {
        "case_id": scope.get("case_id"),
        "provider_selection": provider_id,
        "account_aliases": aliases,
        "status": "blocked_missing_approval_or_safety_prerequisites" if missing else "ready_for_manual_operator_review",
        "missing_requirements": missing,
        "provider_capabilities": capabilities,
        "providers_requiring_official_support": unsupported,
        "automated_execution_allowed": False,
        "server_verification_available": False,
        "state_change_performed": False,
        "decision": (
            "Do not perform a state-changing test until every missing requirement is resolved "
            "and the provider's documented workflow is confirmed to apply to this exact relationship."
            if missing else
            "Scope gates are present. This is not authorization from a provider and does not enable automation; "
            "a human must review the exact relationship and official procedure."
        ),
    }
