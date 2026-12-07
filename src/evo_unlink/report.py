"""Build machine-readable and browser-viewable assessment reports."""
import html
import json
from datetime import datetime, timezone
from pathlib import Path


def build_report(scope_path, observations_path=None, verification_path=None):
    scope_data = json.loads(Path(scope_path).read_text(encoding="utf-8"))
    observations = []
    if observations_path and Path(observations_path).exists():
        for line_number, line in enumerate(
            Path(observations_path).read_text(encoding="utf-8").splitlines(), start=1
        ):
            if line.strip():
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid observation JSON on line {line_number}: {exc}"
                    ) from exc
                if not isinstance(item, dict):
                    raise ValueError(f"Observation on line {line_number} must be an object.")
                observations.append(item)
    verification = None
    if verification_path:
        verification = json.loads(Path(verification_path).read_text(encoding="utf-8"))
        if not isinstance(verification, dict):
            raise ValueError("Verification file must contain a JSON object.")
        if verification.get("independently_verified") is True:
            raise ValueError(
                "This toolkit cannot accept an independent-verification flag as proof."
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


def render_html(report_data):
    """Render a self-contained HTML report; escape every evidence-derived string."""
    scope_data = report_data.get("scope") or {}
    observations = report_data.get("observations") or []
    rows = []
    for item in observations:
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(item.get('timestamp', '')))}</td>"
            f"<td>{html.escape(str(item.get('kind', '')))}</td>"
            f"<td>{html.escape(str(item.get('note', '')))}</td>"
            f"<td>{html.escape(', '.join(map(str, item.get('evidence', []))))}</td>"
            "</tr>"
        )
    if not rows:
        rows.append('<tr><td colspan="4">No observations recorded.</td></tr>')

    aliases = ", ".join(map(str, scope_data.get("account_aliases", []))) or "None"
    verification = report_data.get("verification") or {}
    verification_state = verification.get("server_state_asserted", "unknown")
    source = verification.get("declared_evidence_source") or "None"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EVØ UNLINK HUNTER — Assessment Report</title>
<style>
:root {{ color-scheme: light; font-family: system-ui, sans-serif; }}
body {{ max-width: 1000px; margin: 2rem auto; padding: 0 1rem; color: #20242a; }}
h1, h2 {{ color: #20242a; }}
.meta, .notice {{ padding: 1rem; border: 1px solid #d7dce2; border-radius: 8px; margin: 1rem 0; }}
.notice {{ background: #fff8e6; }}
table {{ width: 100%; border-collapse: collapse; overflow-wrap: anywhere; }}
th, td {{ border: 1px solid #d7dce2; padding: .65rem; text-align: left; vertical-align: top; }}
th {{ background: #f2f4f7; }}
small {{ color: #5b6572; }}
</style>
</head>
<body>
<h1>EVØ UNLINK HUNTER</h1>
<p>Authorized Android account-link assessment report</p>
<section class="meta">
<p><strong>Case:</strong> {html.escape(str(report_data.get('case_id') or 'Unknown'))}</p>
<p><strong>Environment:</strong> {html.escape(str(report_data.get('environment') or 'Unknown'))}</p>
<p><strong>Generated:</strong> {html.escape(str(report_data.get('generated_at') or ''))}</p>
<p><strong>Test-only scope:</strong> {html.escape(str(scope_data.get('test_only')))}</p>
<p><strong>Scoped assets:</strong> {html.escape(str(scope_data.get('asset_count', 0)))}</p>
<p><strong>Account aliases:</strong> {html.escape(aliases)}</p>
</section>
<section class="notice">
<h2>Assessment: {html.escape(str(report_data.get('assessment', 'INCONCLUSIVE')))}</h2>
<p><strong>Server state declaration:</strong> {html.escape(str(verification_state))}</p>
<p><strong>Declared source reference:</strong> {html.escape(str(source))}</p>
<p><strong>Independent server verification:</strong> No</p>
<p>This report does not prove that an account was unlinked. UI changes, logout, cache clearing,
and operator-entered evidence references are not independent server-side confirmation.</p>
</section>
<h2>Observations ({len(observations)})</h2>
<table>
<thead><tr><th>Timestamp</th><th>Kind</th><th>Note</th><th>Evidence references</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
<p><small>Generated locally by EVØ UNLINK HUNTER. Keep this report within the authorized
assessment scope.</small></p>
</body>
</html>
"""
