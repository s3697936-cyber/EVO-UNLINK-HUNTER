"""One-command, read-only APK assessment pipeline."""
from pathlib import Path

from .apk import inventory_apk
from .jadx import decompile_apk
from .static_analysis import analyze_jadx_output


def analyze_apk(apk_path, output_dir, timeout=180):
    """Inventory, decompile, and statically summarize one APK without executing it."""
    apk_file = Path(apk_path).expanduser().resolve()
    output = Path(output_dir).expanduser().resolve()
    if output.exists():
        raise ValueError(f"Output path already exists; refusing to overwrite: {output}")
    if output == apk_file or apk_file in output.parents:
        raise ValueError("Output directory must not be the APK or inside the APK path.")
    inventory = inventory_apk(apk_file)
    output.mkdir(parents=True, exist_ok=False)
    decompile_dir = output / "jadx"
    try:
        decompile_result = decompile_apk(apk_file, decompile_dir, timeout=timeout)
        static_result = analyze_jadx_output(decompile_dir)
        result = {
            "schema_version": 1,
            "assessment": "read_only_android_apk_static_analysis",
            "input": {
                "file": inventory["file"],
                "size_bytes": inventory["size_bytes"],
                "sha256": inventory["sha256"],
                "archive_entry_count": inventory["entry_count"],
            },
            "inventory": inventory,
            "decompilation": decompile_result,
            "static_analysis": static_result,
            "execution_performed": False,
            "network_requests_sent": False,
            "account_state_changed": False,
            "limitations": [
                "Static analysis only; APK code was not executed.",
                "Server-side behavior and runtime network behavior are not assessed.",
                "Findings are indicators for manual validation, not proof of exploitability.",
            ],
        }
        return result
    except Exception:
        # Keep partial output for forensic transparency; never delete user evidence automatically.
        raise
