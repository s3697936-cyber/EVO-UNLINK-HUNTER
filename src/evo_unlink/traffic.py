"""Offline HAR metadata analysis with aggressive secret redaction."""
import json
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

MAX_ENTRIES = 20000
MAX_QUERY_FIELDS = 200
_SECRET_NAME = re.compile(r"(token|auth|cookie|password|secret|session|key|credential)", re.I)
_ID_SEGMENT = re.compile(r"^(?:[0-9]{4,}|[0-9a-f]{8}-[0-9a-f-]{27,})$", re.I)
_EMAIL_SEGMENT = re.compile(r"^[^/@\s]+@[^/@\s]+\.[^/@\s]+$")
_OPAQUE_SEGMENT = re.compile(r"^[A-Za-z0-9_-]{24,}$")
_SENSITIVE_SEGMENT = re.compile(r"(token|secret|session|auth|reset|password|credential)", re.I)
_LINK_TERMS = ("link", "unlink", "associate", "provider", "account-connection")
_MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _safe_path(path):
    parts = []
    for segment in path.split("/"):
        if _ID_SEGMENT.fullmatch(segment):
            parts.append("{id}")
        elif (
            _EMAIL_SEGMENT.fullmatch(segment)
            or _OPAQUE_SEGMENT.fullmatch(segment)
            or _SENSITIVE_SEGMENT.search(segment)
        ):
            parts.append("{redacted}")
        else:
            parts.append(segment[:100])
    return "/".join(parts)[:500]


def _header_names(headers):
    names = []
    if not isinstance(headers, list):
        return names
    for item in headers:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if isinstance(name, str):
            names.append(name.lower()[:80])
    return sorted(set(names))


def _nonnegative_int(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def analyze_har(path, allowed_hosts):
    """Summarize request metadata only; never return header, cookie, or body values."""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid HAR JSON: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("log"), dict):
        raise ValueError("Input is not a valid HAR log.")
    entries = data["log"].get("entries")
    if not isinstance(entries, list):
        raise ValueError("HAR log entries must be a list.")
    if len(entries) > MAX_ENTRIES:
        raise ValueError(f"HAR contains too many entries (maximum {MAX_ENTRIES}).")
    if not isinstance(allowed_hosts, (list, tuple)):
        raise ValueError("allowed_hosts must be a list of exact hostnames.")
    if any(not isinstance(host, str) for host in allowed_hosts):
        raise ValueError("Every allowed hostname must be a string.")
    allow = {host.strip().lower().rstrip(".") for host in allowed_hosts if host.strip()}
    if not allow:
        raise ValueError("At least one explicitly in-scope hostname is required.")

    findings = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValueError(f"HAR entry {index} must be an object.")
        request = entry.get("request") or {}
        response = entry.get("response") or {}
        if not isinstance(request, dict) or not isinstance(response, dict):
            raise ValueError(f"HAR entry {index} request and response must be objects.")
        url = request.get("url", "")
        if not isinstance(url, str):
            raise ValueError(f"HAR entry {index} URL must be a string.")
        try:
            parsed = urlsplit(url)
            host = (parsed.hostname or "").lower().rstrip(".")
            query = parse_qsl(
                parsed.query,
                keep_blank_values=True,
                max_num_fields=MAX_QUERY_FIELDS,
            )
        except ValueError as exc:
            raise ValueError(f"HAR entry {index} contains a malformed URL or excessive query fields.") from exc
        in_scope = host in allow
        method_value = request.get("method", "GET")
        if not isinstance(method_value, str):
            raise ValueError(f"HAR entry {index} method must be a string.")
        method = method_value.upper()[:12]
        route = _safe_path(parsed.path or "/")
        query_names = sorted({
            name[:80] for name, _ in query if not _SECRET_NAME.search(name)
        })
        link_related = any(term in route.lower() for term in _LINK_TERMS)
        request_headers = _header_names(request.get("headers"))
        response_headers = _header_names(response.get("headers"))
        response_content = response.get("content") or {}
        if not isinstance(response_content, dict):
            response_content = {}
        mime_type = response_content.get("mimeType")
        findings.append({
            "entry_index": index,
            "timestamp": entry.get("startedDateTime") if isinstance(entry.get("startedDateTime"), str) else None,
            "host": host if in_scope else "[redacted-out-of-scope-host]",
            "in_scope": in_scope,
            "method": method,
            "path": route if in_scope else "[redacted-out-of-scope-path]",
            "status": _nonnegative_int(response.get("status")),
            "mime_type": mime_type[:120] if isinstance(mime_type, str) else None,
            "request_header_names": request_headers,
            "response_header_names": response_headers,
            "query_parameter_names": query_names,
            "request_body_bytes": _nonnegative_int(request.get("bodySize")),
            "response_body_bytes": _nonnegative_int(response.get("bodySize")),
            "mutating_method": method in _MUTATING_METHODS,
            "link_related_route_hint": link_related,
        })

    in_scope_entries = [item for item in findings if item["in_scope"]]
    return {
        "source_file": source.name,
        "entry_count": len(findings),
        "in_scope_entry_count": len(in_scope_entries),
        "out_of_scope_entry_count": len(findings) - len(in_scope_entries),
        "allowed_hosts": sorted(allow),
        "entries": findings,
        "read_only": True,
        "secret_values_collected": False,
        "warning": (
            "Offline metadata summary only. HAR files can contain credentials and personal data; "
            "this analyzer intentionally omits values and bodies. Protect the original HAR and "
            "review redacted output before sharing."
        ),
    }
