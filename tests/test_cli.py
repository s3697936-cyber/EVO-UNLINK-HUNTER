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
        "doctor", "gui", "validate-scope", "test-plan", "apk-inventory",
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
