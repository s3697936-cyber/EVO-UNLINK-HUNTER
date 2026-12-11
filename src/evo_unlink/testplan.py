"""Generate a repeatable, non-invasive assessment checklist from the test matrix."""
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


def build_test_plan(case_id, account_aliases):
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id is required.")
    aliases = list(account_aliases)
    if not aliases or any(not isinstance(x, str) or not x.strip() for x in aliases):
        raise ValueError("At least one non-empty test-account alias is required.")
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id,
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
    if not isinstance(data.get("cases"), list):
        raise ValueError("cases must be a list.")
    seen = set()
    for item in data["cases"]:
        if not isinstance(item, dict) or item.get("id") not in {case[0] for case in CASES}:
            raise ValueError("Unknown or malformed test case.")
        if item["id"] in seen:
            raise ValueError("Duplicate test case ID.")
        seen.add(item["id"])
        if item.get("status") not in STATUSES:
            raise ValueError(f"Invalid status for {item['id']}.")
        if item.get("server_side_confirmation") not in {"yes", "no", "unknown"}:
            raise ValueError(f"Invalid server confirmation for {item['id']}.")
    return True
