import json

import pytest

from evo_unlink.audit import append_audit_event, verify_audit_log
from evo_unlink.evidence_receipt import create_receipt, verify_receipt
from evo_unlink.preflight import evaluate_preflight
from evo_unlink.provider_runtime import ProviderSimulator, capability_matrix, get_adapter


def base_scope():
    return {
        "case_id": "GATE-CASE-1",
        "test_only": True,
        "environment": "test",
        "authorization_reference": "PRIVATE-AUTH-REF-2026-001",
        "assets": [{"identifier": "com.activision.callofduty.shooter"}],
        "accounts": [{"alias": "TEST-ACCOUNT", "owner_confirmed": True}],
        "allowed_activities": ["static_apk_analysis"],
    }


def test_preflight_blocks_until_every_state_change_gate_is_explicit():
    result = evaluate_preflight(base_scope(), "multiple")
    assert result["status"] == "blocked_missing_approval_or_safety_prerequisites"
    assert result["automated_execution_allowed"] is False
    assert result["server_verification_available"] is False
    assert len(result["missing_requirements"]) == 6


def test_preflight_ready_means_manual_review_only_not_automation():
    scope = base_scope()
    scope["allowed_activities"].append("provider_unlink_test")
    scope["authorization_scope"] = {
        "providers": ["activision", "facebook", "google", "apple", "game_center", "codm_game_link"],
        "actions": ["unlink_test"],
    }
    scope["change_authorized"] = True
    scope["rollback_plan"] = "Restore the saved test-account link using the official support-approved recovery procedure."
    scope["pre_change_state_evidence"] = ["evidence/baseline-screen.png"]
    result = evaluate_preflight(scope, "multiple")
    assert result["status"] == "ready_for_manual_operator_review"
    assert result["automated_execution_allowed"] is False
    assert result["server_verification_available"] is False
    assert result["state_change_performed"] is False


def test_codm_activision_link_is_not_documented_as_unlinkable():
    matrix = {item["provider"]: item for item in capability_matrix("multiple")}
    assert matrix["codm_game_link"]["documented_operation"] == "not_documented_as_supported"
    assert matrix["codm_game_link"]["live_adapter_registered"] is False
    assert matrix["activision"]["documented_operation"] == "platform_account_unlink_only"


def test_no_live_adapter_can_execute_a_change():
    adapter = get_adapter("facebook")
    with pytest.raises(RuntimeError, match="no approved live adapter"):
        adapter.execute({"environment": "test"})


def test_simulator_never_claims_a_real_action_or_verified_state():
    result = ProviderSimulator("google").execute(
        {"environment": "test", "simulation": True}
    )
    assert result["result"] == "SIMULATED_ONLY"
    assert result["provider_action_executed"] is False
    assert result["server_state"] == "unknown"
    assert result["independently_verified"] is False
    with pytest.raises(ValueError):
        ProviderSimulator("google").execute({"environment": "production", "simulation": True})


def test_audit_chain_detects_tampering_and_rejects_secrets(tmp_path):
    path = tmp_path / "audit.jsonl"
    append_audit_event(path, "CASE-1", "google", "manual_observation", "Provider settings inspected.")
    append_audit_event(path, "CASE-1", "google", "test_blocked", "No documented game unlink action.")
    assert verify_audit_log(path)["valid"] is True

    lines = path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["note"] = "edited after recording"
    lines[0] = json.dumps(record)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert verify_audit_log(path)["valid"] is False

    with pytest.raises(ValueError, match="Sensitive field"):
        append_audit_event(tmp_path / "secret.jsonl", "CASE-1", "google", "manual_observation", "ok", [{"access_token": "abc"}])
    with pytest.raises(ValueError, match="email address"):
        append_audit_event(tmp_path / "email.jsonl", "CASE-1", "google", "manual_observation", "tester@example.com")


def test_evidence_receipt_checks_integrity_but_not_authenticity(tmp_path):
    evidence_dir = tmp_path / "evidence"
    evidence_dir.mkdir()
    evidence = evidence_dir / "support-note.txt"
    evidence.write_text("redacted test evidence", encoding="utf-8")
    receipt = create_receipt(
        evidence, "CASE-2", "activision", "TEST-ALIAS",
        "platform_account_unlink", "official_support"
    )
    assert receipt["source_authenticity_verified"] is False
    assert receipt["server_state_verified"] is False
    assert verify_receipt(receipt, evidence_dir)["valid"] is True

    evidence.write_text("changed evidence", encoding="utf-8")
    result = verify_receipt(receipt, evidence_dir)
    assert result["valid"] is False
    assert result["server_state_verified"] is False


def test_preflight_rejects_unconfirmed_owner_and_duplicate_aliases():
    from evo_unlink.preflight import evaluate_preflight

    data = base_scope()
    data["accounts"][0]["owner_confirmed"] = False
    with pytest.raises(ValueError, match="owner-confirmed"):
        evaluate_preflight(data, "multiple")
    data = base_scope()
    data["accounts"].append({"alias": " TEST-ACCOUNT ", "owner_confirmed": True})
    with pytest.raises(ValueError, match="unique"):
        evaluate_preflight(data, "multiple")
