"""Conservative recording of operator-declared server evidence."""
from datetime import datetime, timezone

VALID_SERVER_STATES = {"confirmed_unlinked", "confirmed_linked", "unknown"}


def make_verification(case_id, ui_state, server_state, server_source=""):
    if not isinstance(case_id, str) or not case_id.strip():
        raise ValueError("case_id is required.")
    if not isinstance(ui_state, str) or not ui_state.strip():
        raise ValueError("ui_state is required.")
    if server_state not in VALID_SERVER_STATES:
        raise ValueError(f"server_state must be one of {sorted(VALID_SERVER_STATES)}")
    if server_state != "unknown" and not server_source.strip():
        raise ValueError("A reference to the declared evidence source is required.")

    if server_state == "confirmed_unlinked":
        conclusion = "UNLINK_STATUS_ASSERTED_FROM_DECLARED_SOURCE_NOT_INDEPENDENTLY_VERIFIED"
    elif server_state == "confirmed_linked":
        conclusion = "LINK_STATUS_ASSERTED_FROM_DECLARED_SOURCE_NOT_INDEPENDENTLY_VERIFIED"
    else:
        conclusion = "INCONCLUSIVE"

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "case_id": case_id,
        "ui_state": ui_state,
        "server_state_asserted": server_state,
        "declared_evidence_source": server_source or None,
        "conclusion": conclusion,
        "independently_verified": False,
        "warning": (
            "This tool records an operator declaration only. It does not validate the source "
            "or independently confirm server-side account-link state. UI state, logout, cache "
            "clearing, or missing controls alone cannot establish unlinking."
        ),
    }
