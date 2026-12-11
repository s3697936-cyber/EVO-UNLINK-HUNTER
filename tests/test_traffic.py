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



def test_har_redacts_opaque_and_sensitive_path_segments(tmp_path):
    path = _har(tmp_path / "path-secrets.har", [{
        "request": {
            "method": "GET",
            "url": "https://api.example.test/v1/users/person@example.test/reset/AbCdEf0123456789AbCdEf0123456789",
        },
        "response": {"status": 200},
    }])
    result = analyze_har(path, ["api.example.test"])
    assert result["entries"][0]["path"] == "/v1/users/{redacted}/{redacted}/{redacted}"


def test_har_rejects_malformed_entry_shapes(tmp_path):
    path = _har(tmp_path / "bad-entry.har", ["not-an-entry"])
    with pytest.raises(ValueError, match="must be an object"):
        analyze_har(path, ["api.example.test"])


def test_har_rejects_excessive_query_parameter_count(tmp_path):
    query = "&".join(f"p{i}=x" for i in range(201))
    path = _har(tmp_path / "too-many-params.har", [{
        "request": {"url": f"https://api.example.test/path?{query}"},
        "response": {},
    }])
    with pytest.raises(ValueError, match="malformed URL or excessive query"):
        analyze_har(path, ["api.example.test"])
