import json

import pytest

from evo_unlink.static_analysis import analyze_jadx_output


def _write_project(root, manifest):
    resources = root / "resources"
    resources.mkdir(parents=True)
    (resources / "AndroidManifest.xml").write_text(manifest, encoding="utf-8")
    sources = root / "sources" / "com" / "example"
    sources.mkdir(parents=True)
    (sources / "Main.java").write_text(
        "package com.example;\npublic class Main extends Activity {}\n",
        encoding="utf-8",
    )


def test_analyze_manifest_and_sources(tmp_path):
    root = tmp_path / "jadx"
    _write_project(root, """<manifest xmlns:android="http://schemas.android.com/apk/res/android"
        package="com.example.app" android:versionName="1.2">
      <uses-sdk android:minSdkVersion="23" android:targetSdkVersion="35"/>
      <uses-permission android:name="android.permission.INTERNET"/>
      <application>
        <activity android:name=".Main" android:exported="true">
          <intent-filter/>
        </activity>
        <service android:name=".Worker"/>
      </application>
    </manifest>""")
    result = analyze_jadx_output(root)
    assert result["app"]["package"] == "com.example.app"
    assert result["app"]["target_sdk"] == "35"
    assert result["app"]["permissions"] == ["android.permission.INTERNET"]
    assert result["app"]["exported_component_count"] == 1
    assert result["source_file_count"] == 1
    assert "Main" in result["declared_class_names_sample"]
    assert result["read_only"] is True


def test_missing_manifest_fails_closed(tmp_path):
    (tmp_path / "sources").mkdir()
    with pytest.raises(FileNotFoundError):
        analyze_jadx_output(tmp_path)


def test_malformed_manifest_is_rejected(tmp_path):
    resources = tmp_path / "resources"
    resources.mkdir()
    (resources / "AndroidManifest.xml").write_text("<manifest>", encoding="utf-8")
    with pytest.raises(ValueError, match="parse"):
        analyze_jadx_output(tmp_path)


def test_manifest_root_must_be_manifest(tmp_path):
    resources = tmp_path / "resources"
    resources.mkdir()
    (resources / "AndroidManifest.xml").write_text("<not-manifest/>", encoding="utf-8")
    with pytest.raises(ValueError, match="root"):
        analyze_jadx_output(tmp_path)


def test_symlinked_sources_directory_is_rejected(tmp_path):
    resources = tmp_path / "resources"
    resources.mkdir()
    (resources / "AndroidManifest.xml").write_text("<manifest/>", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / "sources").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        analyze_jadx_output(tmp_path)


def test_result_is_json_serializable(tmp_path):
    root = tmp_path / "jadx"
    _write_project(root, "<manifest package='com.example'/>")
    json.dumps(analyze_jadx_output(root))



def test_manifest_rejects_dtd_and_entity_declarations(tmp_path):
    resources = tmp_path / "resources"
    resources.mkdir()
    (resources / "AndroidManifest.xml").write_text(
        '<!DOCTYPE manifest [<!ENTITY x "expanded">]><manifest package="&x;"/>',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="DTD and entity"):
        analyze_jadx_output(tmp_path)


def test_source_inventory_enforces_aggregate_size_limit(tmp_path, monkeypatch):
    import evo_unlink.static_analysis as module

    root = tmp_path / "jadx"
    _write_project(root, "<manifest package='com.example'/>")
    monkeypatch.setattr(module, "_MAX_TOTAL_SOURCE_BYTES", 1)
    with pytest.raises(ValueError, match="aggregate safety limit"):
        analyze_jadx_output(root)



def test_manifest_security_indicators_and_deep_link_inventory(tmp_path):
    root = tmp_path / "jadx"
    resources = root / "resources"
    resources.mkdir(parents=True)
    (resources / "AndroidManifest.xml").write_text(
        """<manifest xmlns:android="http://schemas.android.com/apk/res/android"
        package="com.example.app">
          <application android:debuggable="true" android:allowBackup="true"
              android:usesCleartextTraffic="true">
            <activity android:name=".DeepLinkActivity" android:exported="true">
              <intent-filter>
                <action android:name="android.intent.action.VIEW"/>
                <category android:name="android.intent.category.DEFAULT"/>
                <data android:scheme="example" android:host="callback"/>
              </intent-filter>
            </activity>
          </application>
        </manifest>""",
        encoding="utf-8",
    )
    result = analyze_jadx_output(root)
    app = result["app"]
    indicator_ids = {item["id"] for item in app["security_indicators"]}
    assert app["application_security_flags"]["debuggable"] == "true"
    assert app["application_security_flags"]["uses_cleartext_traffic"] == "true"
    assert {
        "debuggable_build",
        "cleartext_traffic_allowed",
        "application_backup_enabled",
        "exported_component_with_intent_filter",
    } <= indicator_ids
    deep_link = app["components"][0]["intent_filters"][0]["data"][0]
    assert deep_link == {"scheme": "example", "host": "callback"}
