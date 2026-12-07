import json

import pytest

from evo_unlink.traffic import analyze_har


def _har(path, entries):
    path.write_text(json.dumps({"log": {"entries": entries}}), encoding="utf-8")
    return path


def test_har_metadata_redacts_secrets_and_out_of_scope_hosts(tmp_path):
    path = _har(tmp_path / "capture.har", [{
        "startedDateTime": "2026-12-07T12:00:00Z",
        "request": {
            "method": "POST",
            "url": "https://api.example.test/v1/accounts/123456/unlink?state=abc&access_token=secret",
            "headers": [{"name": "Authorization", "value": "Bearer top-secret"},
                        {"name": "Content-Type", "value": "application/json"}],
            "bodySize": 42,
            "postData": {"text": "{\"password\":\"dont-print\"}"},
        },
        "response": {
            "status": 200,
            "headers": [{"name": "Set-Cookie", "value": "session=secret"}],
            "content": {"mimeType": "application/json"},
            "bodySize": 12,
        },
    }, {
        "request": {"method": "GET", "url": "https://other.test/private/user/42"},
        "response": {"status": 200},
    }])
    result = analyze_har(path, ["api.example.test"])
    assert result["in_scope_entry_count"] == 1
    item = result["entries"][0]
    assert item["path"] == "/v1/accounts/{id}/unlink"
    assert item["query_parameter_names"] == ["state"]
    assert item["link_related_route_hint"] is True
    assert item["request_header_names"] == ["authorization", "content-type"]
    rendered = json.dumps(result)
    assert "top-secret" not in rendered
    assert "dont-print" not in rendered
    assert "Bearer top-secret" not in rendered
    assert "session=secret" not in rendered
    assert "access_token=secret" not in rendered
    assert result["entries"][1]["host"] == "[redacted-out-of-scope-host]"


def test_har_requires_explicit_host_allowlist(tmp_path):
    path = _har(tmp_path / "empty.har", [])
    with pytest.raises(ValueError, match="hostname"):
        analyze_har(path, [])


def test_har_rejects_invalid_shape(tmp_path):
    path = tmp_path / "bad.har"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="valid HAR"):
        analyze_har(path, ["api.example.test"])


def test_har_entry_limit(tmp_path):
    path = _har(tmp_path / "large.har", [{}] * 20001)
    with pytest.raises(ValueError, match="too many"):
        analyze_har(path, ["api.example.test"])
