import pytest

from evo_unlink.provider_catalog import get_provider, list_providers, resolve_providers
from evo_unlink.unlink_workflow import build_unlink_plan


def valid_scope():
    return {
        "case_id": "MULTI-1",
        "test_only": True,
        "environment": "test",
        "assets": [{"identifier": "test-app"}],
        "accounts": [{"alias": "TEST-ALIAS", "owner_confirmed": True}],
        "allowed_activities": ["static_apk_analysis"],
    }


def test_provider_catalog_has_unique_ids_and_manual_only_actions():
    providers = list_providers()
    ids = [item["id"] for item in providers]
    assert len(ids) == len(set(ids))
    assert all(item["automation"] == "manual_only" for item in providers)


def test_google_and_apple_are_not_conflated():
    assert get_provider("google")["relationship"] == "external_identity_or_app_authorization"
    assert get_provider("apple")["relationship"] == "external_identity_or_app_authorization"
    assert get_provider("game_center")["id"] != get_provider("apple")["id"]


def test_multiple_resolves_all_six_provider_categories():
    assert len(resolve_providers("multiple")) == 6


def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError, match="Unknown provider"):
        resolve_providers("unknown")


def test_work_order_never_claims_to_execute_or_verify_unlink():
    plan = build_unlink_plan(valid_scope(), "multiple")
    assert plan["provider_action_executed"] is False
    assert plan["independently_verified"] is False
    assert plan["server_state"] == "unknown"
    assert plan["execution_mode"] == "manual_operator_handoff_only"


def test_work_order_rejects_duplicate_or_unowned_aliases():
    scope = valid_scope()
    scope["accounts"].append({"alias": " TEST-ALIAS ", "owner_confirmed": True})
    with pytest.raises(ValueError, match="unique"):
        build_unlink_plan(scope, "multiple")
    scope = valid_scope()
    scope["accounts"][0]["owner_confirmed"] = False
    with pytest.raises(ValueError, match="owner-confirmed"):
        build_unlink_plan(scope, "multiple")
