"""Command-line interface."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__, adb, apk, diagnostics, evidence, jadx, observations, report, scope, static_analysis, traffic, verification
from .testplan import build_test_plan, validate_test_plan
from .provider_catalog import list_providers
from .unlink_workflow import build_unlink_plan
from .provider_runtime import capability_matrix
from .preflight import evaluate_preflight
from .audit import append_audit_event, verify_audit_log
from .evidence_receipt import create_receipt, verify_receipt
from .security_matrix import build_security_plan, validate_security_plan
from .cp_lab import run_cp_integrity_suite
from .unlink_lab import run_unlink_lifecycle_suite
from .apk_assessment import analyze_apk


def write_json(data, output):
    rendered = json.dumps(data, ensure_ascii=False, indent=2)
    if output:
        target = Path(output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote {target}")
    else:
        print(rendered)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="evo-unlink",
        description="Authorized Android assessment toolkit",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("doctor", help="Check local Python, ADB, and JADX prerequisites")
    p.add_argument("--out")

    p = commands.add_parser("gui", help="Launch the optional desktop assessment workbench")

    p = commands.add_parser("validate-scope")
    p.add_argument("scope_file")

    p = commands.add_parser("security-plan", help="Generate a comprehensive multi-domain security assessment plan")
    p.add_argument("--scope", required=True, help="Validated private test-only scope JSON")
    p.add_argument("--out", default="evidence/security-plan.json")

    p = commands.add_parser("validate-security-plan", help="Validate a comprehensive security plan")
    p.add_argument("plan_file")

    p = commands.add_parser("cp-lab", help="Run offline synthetic CP economy integrity tests; no network or live accounts")

    commands.add_parser("unlink-lab", help="Run local synthetic provider-link lifecycle tests; no network or live accounts")

    p = commands.add_parser("test-plan", help="Generate a 14-case manual assessment checklist")
    p.add_argument("--scope", required=True, help="Validated private test-only scope JSON")
    p.add_argument("--out", default="evidence/test-plan.json")

    p = commands.add_parser("validate-plan", help="Validate a completed 14-case test-plan JSON")
    p.add_argument("plan_file")

    commands.add_parser("providers", help="List supported account-link provider categories and limitations")
    p = commands.add_parser("unlink-plan", help="Generate a provider-aware manual unlink work order; performs no account changes")
    p.add_argument("--scope", required=True, help="Validated private test-only scope JSON")
    p.add_argument("--provider", required=True, choices=["multiple", "activision", "facebook", "google", "apple", "game_center", "codm_game_link"])
    p.add_argument("--out", default="evidence/unlink-work-order.json")

    p = commands.add_parser("capabilities", help="Show documented provider operations and available adapters")
    p.add_argument("--provider", default="multiple", choices=["multiple", "activision", "facebook", "google", "apple", "game_center", "codm_game_link"])
    p.add_argument("--out")

    p = commands.add_parser("preflight", help="Check test-scope approvals and rollback prerequisites; performs no action")
    p.add_argument("--scope", required=True)
    p.add_argument("--provider", default="multiple", choices=["multiple", "activision", "facebook", "google", "apple", "game_center", "codm_game_link"])
    p.add_argument("--out", default="evidence/preflight.json")

    p = commands.add_parser("audit-event", help="Append a redacted hash-chained local audit event")
    p.add_argument("--case", required=True)
    p.add_argument("--provider", required=True)
    p.add_argument("--event", required=True, choices=["preflight_completed", "operator_reviewed", "test_blocked", "provider_confirmation_recorded", "server_evidence_attached", "manual_observation"])
    p.add_argument("--note", required=True)
    p.add_argument("--evidence-ref", action="append", default=[])
    p.add_argument("--out", default="evidence/audit.jsonl")

    p = commands.add_parser("audit-verify", help="Verify the local audit hash chain")
    p.add_argument("audit_file")

    p = commands.add_parser("evidence-receipt", help="Create a SHA-256 receipt for one evidence file")
    p.add_argument("evidence_file")
    p.add_argument("--case", required=True)
    p.add_argument("--provider", required=True)
    p.add_argument("--account-alias", required=True)
    p.add_argument("--relationship", required=True)
    p.add_argument("--source-kind", required=True, choices=["official_portal", "official_support", "program_attestation", "test_environment_log", "manual_capture"])
    p.add_argument("--out", default="evidence/evidence-receipt.json")

    p = commands.add_parser("verify-receipt", help="Recheck evidence-file integrity against a receipt")
    p.add_argument("receipt_file")
    p.add_argument("--evidence-dir", required=True)

    p = commands.add_parser("analyze-apk", help="Run the complete read-only APK inventory, JADX, and static-analysis pipeline")
    p.add_argument("apk_file")
    p.add_argument("--out-dir", required=True, help="New output directory; existing paths are never overwritten")
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--out", help="Optional JSON report path; defaults to stdout")

    p = commands.add_parser("apk-inventory")
    p.add_argument("apk_file")
    p.add_argument("--out")

    p = commands.add_parser("jadx-decompile")
    p.add_argument("apk_file")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--out")

    p = commands.add_parser("analyze-jadx")
    p.add_argument("project_dir", help="Completed JADX output directory")
    p.add_argument("--out")

    p = commands.add_parser("adb-devices")
    p.add_argument("--package", help="Optional Android package name for installed/version metadata.")
    p.add_argument("--out")

    p = commands.add_parser("adb-export-codm-global", help="Copy CODM Global base/split APKs from one selected device")
    p.add_argument("--serial", required=True, help="Exact ADB serial shown by adb devices -l")
    p.add_argument("--out-dir", required=True, help="New directory; existing paths are never overwritten")

    p = commands.add_parser("analyze-har", help="Summarize HAR traffic metadata without exposing secret values")
    p.add_argument("har_file")
    p.add_argument("--allowed-host", action="append", required=True,
                   help="Exact in-scope hostname; repeat for each approved host")
    p.add_argument("--out")

    p = commands.add_parser("observe")
    p.add_argument("--case", required=True)
    p.add_argument("--kind", required=True, choices=sorted(observations.ALLOWED_KINDS))
    p.add_argument("--note", required=True)
    p.add_argument("--evidence", action="append", default=[])
    p.add_argument("--out", default="evidence/observations.jsonl")

    p = commands.add_parser("verify")
    p.add_argument("--case", required=True)
    p.add_argument("--ui-state", required=True)
    p.add_argument("--server-state", choices=sorted(verification.VALID_SERVER_STATES), default="unknown")
    p.add_argument("--server-source", default="")
    p.add_argument("--out")

    p = commands.add_parser("hash-evidence")
    p.add_argument("directory")
    p.add_argument("--out", default="evidence/manifest.json")

    p = commands.add_parser("report")
    p.add_argument("--scope", required=True)
    p.add_argument("--observations")
    p.add_argument("--verification")
    p.add_argument("--format", choices=("json", "html"), default="json")
    p.add_argument("--out", default="reports/assessment.json")
    return parser


def main():
    args = build_parser().parse_args()
    try:
        if args.command == "doctor":
            write_json(diagnostics.collect_diagnostics(), args.out)
        elif args.command == "gui":
            from .gui import main as gui_main
            gui_main()
        elif args.command == "validate-scope":
            data = scope.load_scope(args.scope_file)
            print(f"Scope valid: {data['case_id']} ({len(data['assets'])} asset(s))")
        elif args.command == "security-plan":
            data = scope.load_scope(args.scope)
            aliases = [account["alias"] for account in data["accounts"]]
            write_json(build_security_plan(data["case_id"], aliases), args.out)
        elif args.command == "validate-security-plan":
            data = json.loads(Path(args.plan_file).read_text(encoding="utf-8"))
            result = validate_security_plan(data)
            write_json(result, None)
        elif args.command == "cp-lab":
            result = run_cp_integrity_suite()
            write_json(result, None)
            if result["failed"]:
                raise ValueError("One or more offline CP simulator checks failed.")
        elif args.command == "unlink-lab":
            result = run_unlink_lifecycle_suite()
            write_json(result, None)
            if result["failed"]:
                raise ValueError("One or more local unlink lifecycle simulator checks failed.")
        elif args.command == "test-plan":
            data = scope.load_scope(args.scope)
            aliases = [account["alias"] for account in data["accounts"]]
            write_json(build_test_plan(data["case_id"], aliases), args.out)
        elif args.command == "validate-plan":
            data = json.loads(Path(args.plan_file).read_text(encoding="utf-8"))
            validate_test_plan(data)
            print(f"Test plan valid: {data['case_id']} ({len(data['cases'])} cases)")
        elif args.command == "providers":
            write_json({"providers": list_providers()}, None)
        elif args.command == "unlink-plan":
            data = scope.load_scope(args.scope)
            write_json(build_unlink_plan(data, args.provider), args.out)
        elif args.command == "capabilities":
            write_json({"providers": capability_matrix(args.provider)}, args.out)
        elif args.command == "preflight":
            data = scope.load_scope(args.scope)
            write_json(evaluate_preflight(data, args.provider), args.out)
        elif args.command == "audit-event":
            record = append_audit_event(
                args.out, args.case, args.provider, args.event, args.note, args.evidence_ref
            )
            print(json.dumps(record, ensure_ascii=False, indent=2))
        elif args.command == "audit-verify":
            result = verify_audit_log(args.audit_file)
            write_json(result, None)
            if not result["valid"]:
                raise ValueError("Audit log integrity check failed.")
        elif args.command == "evidence-receipt":
            receipt = create_receipt(
                args.evidence_file, args.case, args.provider, args.account_alias,
                args.relationship, args.source_kind
            )
            write_json(receipt, args.out)
        elif args.command == "verify-receipt":
            receipt = json.loads(Path(args.receipt_file).read_text(encoding="utf-8"))
            result = verify_receipt(receipt, args.evidence_dir)
            write_json(result, None)
            if not result["valid"]:
                raise ValueError("Evidence receipt does not match the current file.")
        elif args.command == "analyze-apk":
            write_json(analyze_apk(args.apk_file, args.out_dir, args.timeout), args.out)
        elif args.command == "apk-inventory":
            write_json(apk.inventory_apk(args.apk_file), args.out)
        elif args.command == "jadx-decompile":
            write_json(jadx.decompile_apk(args.apk_file, args.out_dir, args.timeout), args.out)
        elif args.command == "analyze-jadx":
            write_json(static_analysis.analyze_jadx_output(args.project_dir), args.out)
        elif args.command == "adb-devices":
            write_json(adb.inventory_devices(args.package), args.out)
        elif args.command == "adb-export-codm-global":
            write_json(
                adb.export_codm_global_apks(args.serial, args.out_dir),
                str(Path(args.out_dir) / "export-manifest.json"),
            )
        elif args.command == "analyze-har":
            write_json(traffic.analyze_har(args.har_file, args.allowed_host), args.out)
        elif args.command == "observe":
            record = observations.append_observation(
                args.out, args.case, args.kind, args.note, args.evidence
            )
            print(json.dumps(record, ensure_ascii=False, indent=2))
        elif args.command == "verify":
            result = verification.make_verification(
                args.case, args.ui_state, args.server_state, args.server_source
            )
            write_json(result, args.out)
        elif args.command == "hash-evidence":
            manifest = evidence.build_manifest(args.directory, args.out)
            print(f"Hashed {len(manifest['files'])} file(s) -> {args.out}")
        elif args.command == "report":
            result = report.build_report(args.scope, args.observations, args.verification)
            if args.format == "html":
                rendered = report.render_html(result)
                output = args.out or "reports/assessment.html"
                target = Path(output)
                if target.suffix.lower() != ".html":
                    target = target.with_suffix(".html")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(rendered, encoding="utf-8")
                print(f"Wrote {target}")
            else:
                write_json(result, args.out)
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
