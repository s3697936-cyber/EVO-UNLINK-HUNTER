import pytest

from evo_unlink.security_matrix import build_security_plan, validate_security_plan


def test_security_plan_covers_major_domains():
    plan = build_security_plan("CASE-1", ["TEST-01"])
    assert len(plan["domains"]) == 12
    assert len(plan["cases"]) >= 35
    assert any(case["domain"] == "cp_economy" for case in plan["cases"])
    assert validate_security_plan(plan)["valid"] is True
    assert plan["execution_enabled"] is False


def test_security_plan_rejects_duplicate_aliases():
    with pytest.raises(ValueError):
        build_security_plan("CASE-1", ["TEST-01", "TEST-01"])


def test_security_plan_rejects_execution_claims():
    plan = build_security_plan("CASE-1", ["TEST-01"])
    plan["execution_enabled"] = True
    with pytest.raises(ValueError):
        validate_security_plan(plan)
