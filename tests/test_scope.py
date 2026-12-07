import json
import pytest
from evo_unlink.scope import ScopeError, load_scope

def test_valid_scope(tmp_path):
    data = {
        "case_id": "C-1", "test_only": True, "environment": "test",
        "assets": [{"identifier": "test-app"}],
        "accounts": [{"owner_confirmed": True}],
        "allowed_activities": ["static_apk_analysis"]
    }
    path = tmp_path / "scope.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert load_scope(path)["case_id"] == "C-1"

def test_rejects_non_test_scope(tmp_path):
    path = tmp_path / "scope.json"
    path.write_text(json.dumps({"test_only": False}), encoding="utf-8")
    with pytest.raises(ScopeError):
        load_scope(path)
