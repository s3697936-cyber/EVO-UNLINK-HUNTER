from evo_unlink import diagnostics


def test_diagnostics_reports_missing_tools(monkeypatch):
    monkeypatch.setattr(diagnostics.shutil, "which", lambda name: None)
    result = diagnostics.collect_diagnostics()
    assert result["tools"]["adb"]["available"] is False
    assert result["tools"]["jadx"]["available"] is False
    assert result["python"]["version"]
    assert result["host"]["system"]


def test_probe_tool_reports_version(monkeypatch):
    class Result:
        stdout = "Android Debug Bridge version 1.0.41\nVersion 35.0.2"
        stderr = ""
        returncode = 0

    monkeypatch.setattr(diagnostics.shutil, "which", lambda name: "/usr/bin/adb")
    monkeypatch.setattr(diagnostics.subprocess, "run", lambda *args, **kwargs: Result())
    result = diagnostics._probe_tool("adb", ["version"])
    assert result["available"] is True
    assert "1.0.41" in result["version"]
    assert result["error"] is None
