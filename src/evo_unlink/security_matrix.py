"""Structured security assessment matrix for authorized CODM test environments.

This module creates test plans only. It never sends network traffic or changes accounts.
"""
from datetime import datetime, timezone

DOMAINS = {
    "account_linking": {
        "title": "Account linking and unlinking",
        "checks": [
            "Map each provider relationship and its authoritative owner.",
            "Compare client UI state with independently supplied server evidence.",
            "Test link/unlink state transitions using isolated test identities.",
            "Check recovery and rollback behavior after an approved test transition.",
        ],
    },
    "authentication": {
        "title": "Authentication and identity",
        "checks": [
            "Review login state transitions and error handling.",
            "Check account-enumeration resistance in approved test interfaces.",
            "Verify re-authentication requirements for sensitive account changes.",
        ],
    },
    "session_security": {
        "title": "Session lifecycle and protection",
        "checks": [
            "Verify session expiry and revocation behavior with synthetic sessions.",
            "Check logout invalidation using the test environment's verification oracle.",
            "Confirm sensitive session material is not written to logs or evidence.",
        ],
    },
    "authorization": {
        "title": "Authorization and access control",
        "checks": [
            "Verify object-level authorization across isolated test accounts.",
            "Check role and ownership boundaries for account operations.",
            "Confirm denied operations leave server state unchanged.",
        ],
    },
    "api_security": {
        "title": "API contract and security",
        "checks": [
            "Inventory documented in-scope API operations and schemas.",
            "Validate input constraints and error handling in the test harness.",
            "Check authorization decisions and state consistency.",
            "Verify rate-limit behavior using bounded, low-volume test cases.",
        ],
    },
    "cp_economy": {
        "title": "CP economy and purchase integrity",
        "checks": [
            "Verify purchase receipt authenticity in the isolated economy simulator.",
            "Verify transaction idempotency against duplicate delivery.",
            "Reject altered amounts, unknown products, and invalid receipt signatures.",
            "Verify refund and reversal idempotency.",
            "Ensure failed or rejected transactions never change the ledger.",
            "Verify balance invariants and prevent negative balances.",
        ],
    },
    "device_binding": {
        "title": "Device binding and trust",
        "checks": [
            "Map device-binding state transitions on test accounts.",
            "Verify device removal and recovery authorization requirements.",
            "Check that local device reset is not misreported as server-side unlink.",
        ],
    },
    "client_integrity": {
        "title": "Android client integrity",
        "checks": [
            "Inventory manifest, exported components, permissions, and deep links.",
            "Review network security configuration and embedded SDK inventory.",
            "Inspect local storage boundaries and sensitive-data exposure.",
            "Review native libraries and app update integrity controls.",
        ],
    },
    "privacy_storage": {
        "title": "Privacy and local data handling",
        "checks": [
            "Check local data minimization and retention behavior.",
            "Verify logs and crash reports redact credentials and identifiers.",
            "Check backup and exported-file handling on test devices.",
        ],
    },
    "anti_tamper": {
        "title": "Client tamper-resistance",
        "checks": [
            "Document integrity controls and their expected failure behavior.",
            "Verify the server does not trust client-only economy or entitlement state.",
            "Record tamper-detection outcomes without modifying production clients.",
        ],
    },
    "availability": {
        "title": "Resilience and abuse controls",
        "checks": [
            "Review documented throttling and lockout policies.",
            "Run bounded resilience checks only against an isolated test service.",
            "Verify graceful rejection and recovery after test throttling.",
        ],
    },
    "recovery": {
        "title": "Account recovery and support workflows",
        "checks": [
            "Review recovery identity proofing and ownership checks.",
            "Verify recovery cannot silently reattach an unintended provider.",
            "Check auditability of recovery and support-side changes.",
        ],
    },
}

def build_security_plan(case_id, account_aliases):
    """Build a deterministic, non-executing plan for the supplied test aliases."""
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id must be a non-empty string.")
    aliases = list(account_aliases)
    if not aliases or any(not isinstance(x, str) or not x.strip() for x in aliases):
        raise ValueError("At least one non-empty test-account alias is required.")
    if len(set(aliases)) != len(aliases):
        raise ValueError("Test-account aliases must be unique.")
    cases = []
    for domain_id, domain in DOMAINS.items():
        for index, check in enumerate(domain["checks"], start=1):
            cases.append({
                "id": f"{domain_id.upper()}-{index:02d}",
                "domain": domain_id,
                "title": domain["title"],
                "objective": check,
                "status": "not_run",
                "account_aliases": aliases,
                "evidence_refs": [],
                "execution_mode": "operator_or_isolated_harness",
            })
    return {
        "schema_version": 1,
        "case_id": case_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "execution_enabled": False,
        "network_requests_sent": False,
        "account_state_changed": False,
        "domains": [
            {"id": key, "title": value["title"], "case_count": len(value["checks"])}
            for key, value in DOMAINS.items()
        ],
        "account_aliases": aliases,
        "cases": cases,
        "limitations": [
            "This is a plan, not proof that a test was executed.",
            "Use only isolated test services and accounts explicitly in scope.",
            "No production endpoint, game account, payment provider, or live CP balance is contacted.",
        ],
    }

def validate_security_plan(plan):
    if not isinstance(plan, dict) or plan.get("schema_version") != 1:
        raise ValueError("Unsupported security-plan schema.")
    cases = plan.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Security plan must contain cases.")
    ids = [item.get("id") for item in cases if isinstance(item, dict)]
    if len(ids) != len(cases) or len(set(ids)) != len(ids):
        raise ValueError("Security-plan case IDs must be present and unique.")
    if plan.get("execution_enabled") is not False:
        raise ValueError("A generated security plan must not enable execution.")
    if plan.get("network_requests_sent") is not False or plan.get("account_state_changed") is not False:
        raise ValueError("A generated security plan must not claim external activity.")
    return {"valid": True, "case_count": len(cases), "domain_count": len(plan.get("domains", []))}
