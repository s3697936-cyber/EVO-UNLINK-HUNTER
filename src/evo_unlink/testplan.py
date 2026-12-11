"""Generate and validate a repeatable, non-invasive assessment checklist."""
from datetime import datetime, timezone

CASES = (
    ("LINK-01", "Ownership enforcement", "Only the authenticated owner can request a link-state change."),
    ("LINK-02", "Provider binding", "A provider identity cannot be attached to the wrong game account."),
    ("LINK-03", "State transitions", "Document the allowed link-state transitions and their authoritative outcomes."),
    ("LINK-04", "Idempotency", "Repeated authorized requests do not create inconsistent state."),
    ("LINK-05", "Stale state", "Outdated client state cannot overwrite a newer authoritative state."),
    ("LINK-06", "Concurrency", "Concurrent changes preserve a consistent final mapping."),
    ("LINK-07", "Replay resistance", "A prior operation cannot be reused outside its intended context."),
    ("LINK-08", "Cross-account isolation", "An operation for one test account cannot affect another."),
    ("LINK-09", "Session/context binding", "The change is associated with the intended authenticated test account."),
    ("LINK-10", "Origin protections", "Browser-originated changes enforce the expected origin and anti-CSRF controls."),
    ("LINK-11", "Recovery consistency", "Recovery does not silently restore a removed provider association."),
    ("LINK-12", "Error handling", "Failures do not expose secrets or unrelated account data."),
    ("LINK-13", "Rate controls", "Repeated state-change attempts are bounded and safely rejected."),
    ("LINK-14", "Auditability", "Successful and rejected changes produce attributable audit records."),
)
STATUSES = {"not_run", "pass", "fail", "blocked", "inconclusive"}
SERVER_CONFIRMATIONS = {"yes", "no", "unknown"}
_CASE_BY_ID = {case[0]: case for case in CASES}


def build_test_plan(case_id, account_aliases):
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id is required.")
    if isinstance(account_aliases, (str, bytes)):
        raise ValueError("account_aliases must be a sequence of aliases, not a string.")
    aliases = list(account_aliases)
    if not aliases or any(not isinstance(x, str) or not x.strip() for x in aliases):
        raise ValueError("At least one non-empty test-account alias is required.")
    aliases = [alias.strip() for alias in aliases]
    if len(set(aliases)) != len(aliases):
        raise ValueError("Test-account aliases must be unique.")
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id.strip(),
        "account_aliases": aliases,
        "execution_mode": "manual_authorized_test_only",
        "cases": [
            {
                "id": case_id_value,
                "area": area,
                "objective": objective,
                "status": "not_run",
                "observed_result": None,
                "evidence_references": [],
                "server_side_confirmation": "unknown",
            }
            for case_id_value, area, objective in CASES
        ],
        "guardrails": [
            "Use only assets and accounts explicitly in the written scope.",
            "Do not test third-party identity-provider infrastructure without its own authorization.",
            "Do not collect passwords, tokens, cookies, or session material.",
            "Stop on impact to another user, unexpected account lockout, or service instability.",
            "A client-side change is not proof of a server-side unlink.",
            "No network requests or account changes are performed by this plan generator.",
        ],
    }


def validate_test_plan(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported test-plan document.")
    if not isinstance(data.get("case_id"), str) or not data["case_id"].strip():
        raise ValueError("case_id must be a non-empty string.")
    aliases = data.get("account_aliases")
    if (
        not isinstance(aliases, list)
        or not aliases
        or any(not isinstance(alias, str) or not alias.strip() for alias in aliases)
        or any(alias != alias.strip() for alias in aliases if isinstance(alias, str))
        or len({alias.strip() for alias in aliases if isinstance(alias, str)}) != len(aliases)
    ):
        raise ValueError("account_aliases must contain unique, non-empty aliases.")
    if data.get("execution_mode") != "manual_authorized_test_only":
        raise ValueError("Unsupported test-plan execution mode.")
    guardrails = data.get("guardrails")
    if (
        not isinstance(guardrails, list)
        or not guardrails
        or any(not isinstance(item, str) or not item.strip() for item in guardrails)
    ):
        raise ValueError("guardrails must be a non-empty list of non-empty strings.")
    cases = data.get("cases")
    if not isinstance(cases, list) or len(cases) != len(CASES):
        raise ValueError("A complete test plan must contain exactly 14 cases.")
    seen = set()
    for item in cases:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("id"), str)
            or item["id"] not in _CASE_BY_ID
        ):
            raise ValueError("Unknown or malformed test case.")
        case_id = item["id"]
        expected = _CASE_BY_ID[case_id]
        if item.get("area") != expected[1] or item.get("objective") != expected[2]:
            raise ValueError(f"Case definition was modified for {case_id}.")
        if case_id in seen:
            raise ValueError("Duplicate test case ID.")
        seen.add(case_id)
        status = item.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError(f"Invalid status for {case_id}.")
        confirmation = item.get("server_side_confirmation")
        if not isinstance(confirmation, str) or confirmation not in SERVER_CONFIRMATIONS:
            raise ValueError(f"Invalid server confirmation for {case_id}.")
        if item.get("observed_result") is not None and not isinstance(item["observed_result"], str):
            raise ValueError(f"observed_result must be text or null for {case_id}.")
        evidence = item.get("evidence_references")
        if not isinstance(evidence, list) or any(
            not isinstance(ref, str) or not ref.strip() for ref in evidence
        ):
            raise ValueError(f"evidence_references must be a list of non-empty strings for {case_id}.")
    if seen != set(_CASE_BY_ID):
        raise ValueError("Test plan is missing one or more required case IDs.")
    return True
