"""Bounded, read-only inventory of JADX's decoded Android project output.

This module parses only the decoded text manifest and inventories source files.
It does not execute app code, inspect credential stores, or extract secrets.
"""
import xml.etree.ElementTree as ET
from pathlib import Path

_ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
_MAX_MANIFEST_BYTES = 2 * 1024 * 1024
_MAX_SOURCE_FILES = 100_000
_MAX_TOTAL_SOURCE_BYTES = 256 * 1024 * 1024
_MAX_SOURCE_FILE_BYTES = 5 * 1024 * 1024


def _android_attr(element, name):
    return element.attrib.get(_ANDROID_NS + name)


def _manifest_path(root):
    candidates = (root / "resources" / "AndroidManifest.xml", root / "AndroidManifest.xml")
    for candidate in candidates:
        if not candidate.is_file() or candidate.is_symlink():
            continue
        resolved = candidate.resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            continue
        return candidate
    raise FileNotFoundError("Decoded AndroidManifest.xml not found inside JADX output.")


def _parse_manifest(path):
    if path.stat().st_size > _MAX_MANIFEST_BYTES:
        raise ValueError("Decoded AndroidManifest.xml exceeds the 2 MiB safety limit.")
    raw = path.read_bytes()
    upper_raw = raw.upper()
    if b"<!DOCTYPE" in upper_raw or b"<!ENTITY" in upper_raw:
        raise ValueError("DTD and entity declarations are not supported in AndroidManifest.xml.")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError(f"Unable to parse decoded AndroidManifest.xml: {exc}") from exc
    if root.tag != "manifest":
        raise ValueError("AndroidManifest.xml root element is not <manifest>.")

    permissions = sorted({
        _android_attr(element, "name") or ""
        for element in root
        if element.tag in {"uses-permission", "uses-permission-sdk-23"}
        and _android_attr(element, "name")
    })
    sdk = root.find("uses-sdk")
    application = root.find("application")
    components = []
    app_flags = {}
    if application is not None:
        app_flags = {
            "debuggable": _android_attr(application, "debuggable"),
            "allow_backup": _android_attr(application, "allowBackup"),
            "uses_cleartext_traffic": _android_attr(application, "usesCleartextTraffic"),
            "network_security_config": _android_attr(application, "networkSecurityConfig"),
            "data_extraction_rules": _android_attr(application, "dataExtractionRules"),
            "full_backup_content": _android_attr(application, "fullBackupContent"),
        }
        for tag in ("activity", "activity-alias", "service", "receiver", "provider"):
            for element in application.findall(tag):
                name = _android_attr(element, "name") or ""
                exported = _android_attr(element, "exported")
                filters = []
                for intent_filter in element.findall("intent-filter"):
                    actions = [
                        _android_attr(child, "name") for child in intent_filter.findall("action")
                        if _android_attr(child, "name")
                    ]
                    categories = [
                        _android_attr(child, "name") for child in intent_filter.findall("category")
                        if _android_attr(child, "name")
                    ]
                    data_items = []
                    for data in intent_filter.findall("data"):
                        item = {
                            key: _android_attr(data, key)
                            for key in ("scheme", "host", "port", "path", "pathPrefix", "mimeType")
                            if _android_attr(data, key)
                        }
                        if item:
                            data_items.append(item)
                    filters.append({
                        "actions": sorted(set(actions)),
                        "categories": sorted(set(categories)),
                        "data": data_items,
                    })
                components.append({
                    "type": tag,
                    "name": name,
                    "exported": exported,
                    "has_intent_filter": bool(filters),
                    "intent_filters": filters,
                })
    components.sort(key=lambda item: (item["type"], item["name"]))
    indicators = []
    if app_flags.get("debuggable") == "true":
        indicators.append({"id": "debuggable_build", "severity": "high", "detail": "Application debuggable flag is enabled; confirm this is not a production build."})
    if app_flags.get("uses_cleartext_traffic") == "true":
        indicators.append({"id": "cleartext_traffic_allowed", "severity": "high", "detail": "Manifest allows cleartext traffic; inspect network security policy and actual traffic."})
    if app_flags.get("allow_backup") == "true":
        indicators.append({"id": "application_backup_enabled", "severity": "review", "detail": "Application backup is enabled; verify backup rules exclude sensitive app data."})
    for component in components:
        if component["exported"] == "true" and component["has_intent_filter"]:
            indicators.append({
                "id": "exported_component_with_intent_filter",
                "severity": "review",
                "component": component["name"],
                "detail": "Externally reachable component candidate; verify permission and input validation. This is not proof of a vulnerability.",
            })
    return {
        "package": root.attrib.get("package"),
        "version_code": _android_attr(root, "versionCode"),
        "version_name": _android_attr(root, "versionName"),
        "min_sdk": _android_attr(sdk, "minSdkVersion") if sdk is not None else None,
        "target_sdk": _android_attr(sdk, "targetSdkVersion") if sdk is not None else None,
        "permissions": permissions,
        "components": components,
        "application_security_flags": app_flags,
        "security_indicators": indicators,
        "exported_component_count": sum(item["exported"] == "true" for item in components),
        "components_with_intent_filters": sum(item["has_intent_filter"] for item in components),
    }


def _declared_class_names(content):
    names = set()
    for line in content.splitlines():
        if "class " not in line:
            continue
        candidate = line.split("class ", 1)[1].strip().split(None, 1)[0]
        candidate = candidate.split("<", 1)[0].rstrip("{")
        if candidate and (candidate[0].isalpha() or candidate[0] in "_$"):
            if all(char.isalnum() or char in "_$" for char in candidate):
                names.add(candidate)
    return names


def analyze_jadx_output(output_dir):
    """Return a metadata-only inventory from a completed JADX output directory."""
    root = Path(output_dir).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    manifest = _manifest_path(root)
    source_root = root / "sources"
    source_files = []
    total_source_bytes = 0
    if source_root.exists():
        if source_root.is_symlink() or not source_root.is_dir():
            raise ValueError("JADX sources path must be a real directory, not a symlink.")
        for path in source_root.rglob("*.java"):
            if path.is_symlink():
                continue
            resolved = path.resolve()
            try:
                resolved.relative_to(root)
            except ValueError:
                continue
            if len(source_files) >= _MAX_SOURCE_FILES:
                raise ValueError("JADX output exceeds the 100,000 source-file safety limit.")
            file_size = path.stat().st_size
            total_source_bytes += file_size
            if total_source_bytes > _MAX_TOTAL_SOURCE_BYTES:
                raise ValueError("JADX source inventory exceeds the 256 MiB aggregate safety limit.")
            source_files.append(path)
    class_names = set()
    for path in source_files:
        try:
            if path.stat().st_size > _MAX_SOURCE_FILE_BYTES:
                continue
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        class_names.update(_declared_class_names(content))
    return {
        "analysis_type": "decoded_manifest_and_source_inventory",
        "read_only": True,
        "app": _parse_manifest(manifest),
        "source_file_count": len(source_files),
        "source_bytes_scanned": total_source_bytes,
        "declared_class_name_count": len(class_names),
        "declared_class_names_sample": sorted(class_names)[:200],
        "limitations": [
            "Static inventory only; no application code was executed.",
            "A declared exported component is not by itself proof of an exploitable vulnerability.",
            "Dynamic behavior, server-side controls, and runtime permissions are not assessed.",
            "Only decoded textual AndroidManifest.xml files are supported.",
        ],
    }
