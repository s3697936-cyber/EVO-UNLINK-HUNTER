import json

from evo_unlink.report import build_report, render_html
from evo_unlink.verification import make_verification


def write_scope(tmp_path, case_id="C-2"):
    scope = tmp_path / "scope.json"
    scope.write_text(json.dumps({
        "project": "EVØ UNLINK HUNTER", "case_id": case_id, "environment": "test",
        "test_only": True, "assets": [{}], "accounts": [{"alias": "TEST-1"}]
    }), encoding="utf-8")
    return scope


def test_report_marks_missing_server_verification_inconclusive(tmp_path):
    report = build_report(write_scope(tmp_path))
    assert report["case_id"] == "C-2"
    assert report["assessment"].startswith("INCONCLUSIVE")
    assert report["independent_server_verification"] is False


def test_report_does_not_claim_operator_declaration_is_verified(tmp_path):
    verification = tmp_path / "verification.json"
    verification.write_text(json.dumps(make_verification(
        "C-3", "link screen", "confirmed_unlinked", "local reference"
    )), encoding="utf-8")

    result = build_report(write_scope(tmp_path, "C-3"), verification_path=verification)

    assert result["assessment"].startswith("DECLARATION_RECORDED_ONLY")
    assert result["independent_server_verification"] is False


def test_report_rejects_forged_independent_verification_flag(tmp_path):
    verification = tmp_path / "verification.json"
    verification.write_text(json.dumps({
        "server_state_asserted": "confirmed_unlinked",
        "independently_verified": True,
    }), encoding="utf-8")
    try:
        build_report(write_scope(tmp_path), verification_path=verification)
    except ValueError as exc:
        assert "cannot accept an independent-verification flag" in str(exc)
    else:
        raise AssertionError("Forged independent verification flag was accepted")


def test_html_report_escapes_untrusted_observation_text(tmp_path):
    observations = tmp_path / "observations.jsonl"
    observations.write_text(json.dumps({
        "timestamp": "now", "kind": "ui_state",
        "note": "<script>alert('x')</script>", "evidence": ["<img src=x>"]
    }) + "\n", encoding="utf-8")
    data = build_report(write_scope(tmp_path), observations_path=observations)
    rendered = render_html(data)
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "&lt;img" in rendered


def test_html_report_has_inconclusive_warning_when_no_verification(tmp_path):
    rendered = render_html(build_report(write_scope(tmp_path)))
    assert "INCONCLUSIVE" in rendered
    assert "Independent server verification:</strong> No" in rendered
