import json

from evo_unlink.report import build_report
from evo_unlink.verification import make_verification


def test_report_marks_missing_server_verification_inconclusive(tmp_path):
    scope = tmp_path / "scope.json"
    scope.write_text(json.dumps({
        "project": "EVØ UNLINK HUNTER", "case_id": "C-2", "environment": "test",
        "test_only": True, "assets": [{}], "accounts": [{"alias": "TEST-1"}]
    }), encoding="utf-8")
    report = build_report(scope)
    assert report["case_id"] == "C-2"
    assert report["assessment"].startswith("INCONCLUSIVE")
    assert report["independent_server_verification"] is False


def test_report_does_not_claim_operator_declaration_is_verified(tmp_path):
    scope = tmp_path / "scope.json"
    scope.write_text(json.dumps({
        "case_id": "C-3", "environment": "test", "test_only": True,
        "assets": [], "accounts": []
    }), encoding="utf-8")
    verification = tmp_path / "verification.json"
    verification.write_text(json.dumps(make_verification(
        "C-3", "link screen", "confirmed_unlinked", "local reference"
    )), encoding="utf-8")

    result = build_report(scope, verification_path=verification)

    assert result["assessment"].startswith("DECLARATION_RECORDED_ONLY")
    assert result["independent_server_verification"] is False
