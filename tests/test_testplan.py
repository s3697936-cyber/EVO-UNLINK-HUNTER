import pytest

from evo_unlink.testplan import build_test_plan, validate_test_plan


def test_builds_fourteen_manual_cases():
    plan = build_test_plan("CASE-1", ["TEST-ACCOUNT-01"])
    assert len(plan["cases"]) == 14
    assert plan["execution_mode"] == "manual_authorized_test_only"
    assert validate_test_plan(plan)


def test_rejects_missing_aliases():
    with pytest.raises(ValueError):
        build_test_plan("CASE-1", [])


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
