import json

import pytest

from evo_unlink import cli


def write_valid_scope(tmp_path):
    path = tmp_path / "scope.json"
    path.write_text(
        json.dumps({
            "case_id": "CLI-CASE-1",
            "test_only": True,
            "environment": "test",
            "assets": [{"identifier": "local-test-app"}],
            "accounts": [{"alias": "TEST-ACCOUNT-1", "owner_confirmed": True}],
            "allowed_activities": ["static_apk_analysis"],
        }),
        encoding="utf-8",
    )
    return path


def test_parser_exposes_existing_and_new_commands():
    parser = cli.build_parser()
    choices = next(
        action.choices for action in parser._actions
        if isinstance(action, cli.argparse._SubParsersAction)
    )
    for command in (
        "doctor", "gui", "validate-scope", "test-plan", "validate-plan", "security-plan", "validate-security-plan", "cp-lab", "unlink-lab", "providers", "unlink-plan",
        "capabilities", "preflight", "audit-event", "audit-verify", "evidence-receipt",
        "verify-receipt", "analyze-apk", "apk-inventory",
        "jadx-decompile", "analyze-jadx", "adb-devices",
        "adb-export-codm-global", "analyze-har", "observe", "verify",
        "hash-evidence", "report",
    ):
        assert command in choices


def test_test_plan_command_writes_complete_json(tmp_path, monkeypatch):
    scope_path = write_valid_scope(tmp_path)
    output = tmp_path / "out" / "plan.json"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "test-plan", "--scope", str(scope_path), "--out", str(output)],
    )

    cli.main()

    plan = json.loads(output.read_text(encoding="utf-8"))
    assert plan["case_id"] == "CLI-CASE-1"
    assert len(plan["cases"]) == 14
    assert plan["account_aliases"] == ["TEST-ACCOUNT-1"]


def test_test_plan_command_rejects_invalid_scope(tmp_path, monkeypatch):
    scope_path = tmp_path / "invalid.json"
    scope_path.write_text('{"test_only": false}', encoding="utf-8")
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "test-plan", "--scope", str(scope_path), "--out", str(tmp_path / "plan.json")],
    )

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 2
    assert not (tmp_path / "plan.json").exists()



def test_validate_plan_command_accepts_generated_plan(tmp_path, monkeypatch, capsys):
    from evo_unlink.testplan import build_test_plan

    plan_path = tmp_path / "plan.json"
    plan_path.write_text(
        json.dumps(build_test_plan("CLI-CASE-2", ["TEST-ACCOUNT-2"])),
        encoding="utf-8",
    )
    monkeypatch.setattr("sys.argv", ["evo-unlink", "validate-plan", str(plan_path)])

    cli.main()

    assert "Test plan valid: CLI-CASE-2 (14 cases)" in capsys.readouterr().out


def test_validate_plan_command_rejects_incomplete_plan(tmp_path, monkeypatch):
    from evo_unlink.testplan import build_test_plan

    plan = build_test_plan("CLI-CASE-3", ["TEST-ACCOUNT-3"])
    plan["cases"].pop()
    plan_path = tmp_path / "bad-plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["evo-unlink", "validate-plan", str(plan_path)])

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 2


def test_unlink_plan_command_is_explicitly_manual_and_multi_provider(tmp_path, monkeypatch):
    scope_path = write_valid_scope(tmp_path)
    output = tmp_path / "work-order.json"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "unlink-plan", "--scope", str(scope_path), "--provider", "multiple", "--out", str(output)],
    )

    cli.main()

    plan = json.loads(output.read_text(encoding="utf-8"))
    assert plan["execution_mode"] == "manual_operator_handoff_only"
    assert plan["provider_action_executed"] is False
    assert plan["server_state"] == "unknown"
    assert {item["id"] for item in plan["provider_work_orders"]} == {
        "activision", "facebook", "google", "apple", "game_center", "codm_game_link"
    }


def test_unlink_plan_command_rejects_non_test_scope(tmp_path, monkeypatch):
    scope_path = tmp_path / "out_of_scope.json"
    scope_path.write_text(json.dumps({"test_only": False, "environment": "production"}), encoding="utf-8")
    output = tmp_path / "must-not-exist.json"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "unlink-plan", "--scope", str(scope_path), "--provider", "multiple", "--out", str(output)],
    )
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 2
    assert not output.exists()


def test_capabilities_and_preflight_commands(tmp_path, monkeypatch):
    scope_path = write_valid_scope(tmp_path)
    output = tmp_path / "preflight.json"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "preflight", "--scope", str(scope_path), "--provider", "multiple", "--out", str(output)],
    )
    cli.main()
    result = json.loads(output.read_text(encoding="utf-8"))
    assert result["status"] == "blocked_missing_approval_or_safety_prerequisites"
    assert result["automated_execution_allowed"] is False

    monkeypatch.setattr("sys.argv", ["evo-unlink", "capabilities", "--provider", "multiple"])
    cli.main()


def test_audit_cli_append_and_verify(tmp_path, monkeypatch, capsys):
    path = tmp_path / "audit.jsonl"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "audit-event", "--case", "CLI-CASE", "--provider", "google",
         "--event", "manual_observation", "--note", "Reviewed settings.", "--out", str(path)],
    )
    cli.main()
    monkeypatch.setattr("sys.argv", ["evo-unlink", "audit-verify", str(path)])
    cli.main()
    assert '"valid": true' in capsys.readouterr().out



def test_security_plan_command_writes_multi_domain_plan(tmp_path, monkeypatch):
    scope_path = write_valid_scope(tmp_path)
    output = tmp_path / "security-plan.json"
    monkeypatch.setattr(
        "sys.argv",
        ["evo-unlink", "security-plan", "--scope", str(scope_path), "--out", str(output)],
    )
    cli.main()
    plan = json.loads(output.read_text(encoding="utf-8"))
    assert len(plan["domains"]) == 12
    assert len(plan["cases"]) >= 35
    assert plan["execution_enabled"] is False


def test_cp_lab_command_runs_offline_suite(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["evo-unlink", "cp-lab"])
    cli.main()
    result = json.loads(capsys.readouterr().out)
    assert result["failed"] == 0
    assert result["network_requests_sent"] is False
    assert result["live_cp_balances_changed"] is False



def test_unlink_lab_command_runs_local_lifecycle_suite(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["evo-unlink", "unlink-lab"])
    cli.main()
    result = json.loads(capsys.readouterr().out)
    assert result["failed"] == 0
    assert result["network_requests_sent"] is False
    assert result["live_provider_actions_executed"] is False
    assert result["live_account_state_changed"] is False
