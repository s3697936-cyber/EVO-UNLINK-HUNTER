"""Assemble a concise assessment report from structured local evidence."""
import json
from datetime import datetime, timezone
from pathlib import Path


def build_report(scope_path, observations_path=None, verification_path=None):
    scope_data = json.loads(Path(scope_path).read_text(encoding="utf-8"))
    observations = []
    if observations_path and Path(observations_path).exists():
        for line in Path(observations_path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                observations.append(json.loads(line))
    verification = (
        json.loads(Path(verification_path).read_text(encoding="utf-8"))
        if verification_path
        else None
    )
    if not verification or verification.get("server_state_asserted", "unknown") == "unknown":
        assessment = "INCONCLUSIVE: no server-side evidence declaration was recorded."
    else:
        assessment = (
            "DECLARATION_RECORDED_ONLY: the stated source has not been independently validated."
        )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project": scope_data.get("project", "EVØ UNLINK HUNTER"),
        "case_id": scope_data.get("case_id"),
        "environment": scope_data.get("environment"),
        "scope": {
            "test_only": scope_data.get("test_only"),
            "asset_count": len(scope_data.get("assets", [])),
            "account_aliases": [
                account.get("alias", "UNNAMED")
                for account in scope_data.get("accounts", [])
                if isinstance(account, dict)
            ],
        },
        "observation_count": len(observations),
        "observations": observations,
        "verification": verification,
        "assessment": assessment,
        "independent_server_verification": False,
    }
