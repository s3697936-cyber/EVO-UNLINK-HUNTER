import pytest

from evo_unlink import apk_assessment


def test_pipeline_runs_inventory_decompile_and_static_analysis(tmp_path, monkeypatch):
    apk = tmp_path / "sample.apk"
    apk.write_bytes(b"test apk placeholder")
    output = tmp_path / "assessment"

    monkeypatch.setattr(apk_assessment, "inventory_apk", lambda path: {
        "file": "sample.apk", "size_bytes": 10, "sha256": "a" * 64,
        "entry_count": 1, "entries": [],
    })
    calls = []
    monkeypatch.setattr(apk_assessment, "decompile_apk", lambda source, dest, timeout: (
        calls.append(("decompile", source, dest, timeout)) or {"tool": "jadx"}
    ))
    monkeypatch.setattr(apk_assessment, "analyze_jadx_output", lambda path: (
        calls.append(("analyze", path)) or {"read_only": True}
    ))

    result = apk_assessment.analyze_apk(apk, output)

    assert [call[0] for call in calls] == ["decompile", "analyze"]
    assert result["input"]["sha256"] == "a" * 64
    assert result["execution_performed"] is False
    assert result["network_requests_sent"] is False
    assert result["account_state_changed"] is False


def test_pipeline_refuses_existing_output_directory(tmp_path):
    apk = tmp_path / "sample.apk"
    apk.write_bytes(b"test")
    output = tmp_path / "existing"
    output.mkdir()
    with pytest.raises(ValueError, match="already exists"):
        apk_assessment.analyze_apk(apk, output)


def test_pipeline_refuses_output_inside_apk_path(tmp_path):
    apk = tmp_path / "sample.apk"
    apk.write_bytes(b"test")
    with pytest.raises(ValueError, match="inside the APK path"):
        apk_assessment.analyze_apk(apk, apk / "output")
