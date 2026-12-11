import copy

import pytest

from evo_unlink.testplan import CASES, build_test_plan, validate_test_plan


def test_builds_fourteen_manual_cases():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    assert len(plan["cases"]) == 14
    assert plan["execution_mode"] == "manual_authorized_test_only"
    assert validate_test_plan(plan)


def test_rejects_missing_aliases():
    with pytest.raises(ValueError):
        build_test_plan("CASE-1", [])


@pytest.mark.parametrize("aliases", ["TEST-1", ["", "TEST-2"], ["TEST-1", "TEST-1"]])
def test_rejects_malformed_aliases(aliases):
    with pytest.raises(ValueError):
        build_test_plan("CASE-1", aliases)


def test_rejects_invalid_status():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    plan["cases"][0]["status"] = "executed"
    with pytest.raises(ValueError):
        validate_test_plan(plan)


def test_rejects_duplicate_case_ids():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    plan["cases"][1]["id"] = plan["cases"][0]["id"]
    with pytest.raises(ValueError):
        validate_test_plan(plan)


def test_rejects_incomplete_case_matrix():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    plan["cases"].pop()
    with pytest.raises(ValueError, match="exactly 14"):
        validate_test_plan(plan)


def test_rejects_invalid_evidence_references():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    plan["cases"][0]["evidence_references"] = ["", 12]
    with pytest.raises(ValueError, match="evidence_references"):
        validate_test_plan(plan)


def test_accepts_operator_updates_without_claiming_independent_verification():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    updated = copy.deepcopy(plan)
    updated["cases"][0]["status"] = "pass"
    updated["cases"][0]["observed_result"] = "Observed in authorized test environment"
    updated["cases"][0]["evidence_references"] = ["evidence/observation-1.json"]
    updated["cases"][0]["server_side_confirmation"] = "unknown"
    assert validate_test_plan(updated)
    assert updated["cases"][0]["server_side_confirmation"] == "unknown"
