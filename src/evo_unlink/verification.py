"""Conservative interpretation of unlink verification evidence."""
from datetime import datetime, timezone

VALID_SERVER_STATES = {"confirmed_unlinked", "confirmed_linked", "unknown"}

def make_verification(case_id, ui_state, server_state, server_source=""):
    if server_state not in VALID_SERVER_STATES:
        raise ValueError(f"server_state must be one of {sorted(VALID_SERVER_STATES)}")
    if server_state == "confirmed_unlinked" and not server_source.strip():
        raise ValueError("Trusted server-side evidence source is required for confirmation.")
    if server_state == "confirmed_unlinked":
        conclusion = "UNLINK_CONFIRMED_BY_DECLARED_SERVER_EVIDENCE"
    elif server_state == "confirmed_linked":
        conclusion = "LINK_CONFIRMED_BY_DECLARED_SERVER_EVIDENCE"
    else:
        conclusion = "INCONCLUSIVE"
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id,
        "ui_state": ui_state,
        "server_state": server_state,
        "server_evidence_source": server_source or None,
        "conclusion": conclusion,
        "warning": "UI state, logout, cache clearing, or missing controls alone cannot establish server-side unlinking."
    }
