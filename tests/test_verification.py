import pytest
from evo_unlink.verification import make_verification

def test_ui_only_is_inconclusive():
    result = make_verification("C-1", "logout completed", "unknown")
    assert result["conclusion"] == "INCONCLUSIVE"

def test_unlink_needs_server_evidence():
    with pytest.raises(ValueError):
        make_verification("C-1", "button missing", "confirmed_unlinked")

def test_server_evidence_can_confirm():
    result = make_verification("C-1", "link screen", "confirmed_unlinked", "authorized server audit record")
    assert result["conclusion"].startswith("UNLINK_CONFIRMED")
