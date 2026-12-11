import json

import pytest

from evo_unlink.gui import Workbench


class FakeStringVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


def write_scope(tmp_path, test_only=True):
    path = tmp_path / "scope.json"
    path.write_text(json.dumps({
        "case_id": "GUI-CASE-1",
        "test_only": test_only,
        "environment": "test",
        "assets": [{"identifier": "local-test-app"}],
        "accounts": [{"alias": "GUI-TEST-1", "owner_confirmed": True}],
        "allowed_activities": ["static_apk_analysis"],
    }), encoding="utf-8")
    return path


def test_selected_scope_uses_strict_scope_validator(tmp_path):
    workbench = object.__new__(Workbench)
    path = write_scope(tmp_path)
    workbench.scope_path = FakeStringVar(str(path))

    result = workbench._selected_scope()

    assert result["case_id"] == "GUI-CASE-1"
    assert result["accounts"][0]["alias"] == "GUI-TEST-1"


def test_selected_scope_rejects_non_test_scope(tmp_path, monkeypatch):
    workbench = object.__new__(Workbench)
    path = write_scope(tmp_path, test_only=False)
    workbench.scope_path = FakeStringVar(str(path))
    errors = []
    monkeypatch.setattr("evo_unlink.gui.messagebox.showerror", lambda *args: errors.append(args))

    result = workbench._selected_scope()

    assert result is None
    assert errors
    assert errors[0][0] == "Invalid scope"


def test_provider_work_order_builder_rejects_unowned_scope(tmp_path):
    from evo_unlink.unlink_workflow import build_unlink_plan

    path = write_scope(tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["accounts"][0]["owner_confirmed"] = False
    with pytest.raises(ValueError, match="owner-confirmed"):
        build_unlink_plan(data, "multiple")



def test_unlink_lab_button_handler_runs_offline_command():
    workbench = object.__new__(Workbench)
    calls = []
    workbench._run = lambda args: calls.append(args)
    workbench._unlink_lab()
    assert calls == [["unlink-lab"]]
