import json

import pytest

from evo_unlink.scope import ScopeError, load_scope


def valid_scope():
    return {
        "case_id": "C-1",
        "test_only": True,
        "environment": "test",
        "assets": [{"identifier": "test-app"}],
        "accounts": [{"alias": "TEST-1", "owner_confirmed": True}],
        "allowed_activities": ["static_apk_analysis"],
    }


def write_scope(tmp_path, data):
    path = tmp_path / "scope.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_valid_scope(tmp_path):
    path = write_scope(tmp_path, valid_scope())
    assert load_scope(path)["case_id"] == "C-1"


def test_rejects_non_test_scope(tmp_path):
    data = valid_scope()
    data["test_only"] = False
    with pytest.raises(ScopeError):
        load_scope(write_scope(tmp_path, data))


@pytest.mark.parametrize("field,value", [
    ("assets", [None]),
    ("accounts", [None]),
    ("accounts", [{"alias": "", "owner_confirmed": True}]),
    ("allowed_activities", None),
    ("allowed_activities", "static_apk_analysis"),
])
def test_rejects_malformed_scope_fields(tmp_path, field, value):
    data = valid_scope()
    data[field] = value
    with pytest.raises(ScopeError):
        load_scope(write_scope(tmp_path, data))


def test_rejects_duplicate_account_aliases_after_trimming(tmp_path):
    data = valid_scope()
    data["accounts"].append({"alias": " TEST-1 ", "owner_confirmed": True})
    with pytest.raises(ScopeError, match="aliases must be unique"):
        load_scope(write_scope(tmp_path, data))
