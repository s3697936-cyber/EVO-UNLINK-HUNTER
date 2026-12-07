import pytest

from evo_unlink.verification import make_verification


def test_ui_only_is_inconclusive():
    result = make_verification("C-1", "logout completed", "unknown")
    assert result["conclusion"] == "INCONCLUSIVE"
    assert result["independently_verified"] is False


def test_declared_unlink_source_is_not_misrepresented_as_verified():
    result = make_verification(
        "C-1", "link screen", "confirmed_unlinked", "local audit reference AUDIT-1"
    )
    assert result["conclusion"].startswith("UNLINK_STATUS_ASSERTED")
    assert result["independently_verified"] is False


def test_non_unknown_state_requires_source_reference():
    with pytest.raises(ValueError):
        make_verification("C-1", "button missing", "confirmed_unlinked")
