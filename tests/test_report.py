import json
from evo_unlink.report import build_report

def test_report_marks_missing_server_verification_inconclusive(tmp_path):
    scope = tmp_path / "scope.json"
    scope.write_text(json.dumps({
        "project": "EVØ UNLINK HUNTER", "case_id": "C-2", "environment": "test",
        "test_only": True, "assets": [{}], "accounts": [{"alias": "TEST-1"}]
    }), encoding="utf-8")
    report = build_report(scope)
    assert report["case_id"] == "C-2"
    assert report["assessment"].startswith("INCONCLUSIVE")
